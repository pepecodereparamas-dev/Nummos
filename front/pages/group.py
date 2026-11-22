from datetime import date
from PySide6.QtCore import Slot, Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTableWidget, QTableWidgetItem, QDialog, QSizePolicy, QHeaderView
)
from database.models import Invoice, InvoiceStatus, PaymentMethod
from src.router import Router, Message
from front.pages.small import RelationSelector, ClientSmallPage, DangerConfirmDialog
from front.assets.texts import DANGER_CONFIRM_DIALOG


class GroupAlbaranesPage(QWidget):

    def __init__(self, data=None):
        super().__init__()

        self._current_client_id: int | None = None
        self._albaranes: list[dict] = []

        self.client_selector = RelationSelector(ClientSmallPage)

        client_row = QHBoxLayout()
        client_row.addWidget(self.client_selector.line_edit)
        client_row.addWidget(self.client_selector.select_button)

        self.info_label = QLabel("Selecciona un cliente para ver sus albaranes pendientes.")
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.table = QTableWidget(0, 4)
        self.table.setObjectName("compactTable")
        self.table.setHorizontalHeaderLabels(["Agrupar", "Nº albarán", "Fecha", "Total"])
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionMode(QTableWidget.NoSelection)
        self.table.setShowGrid(True)
        self.table.setFixedHeight(300)
        self.table.itemChanged.connect(self._update_group_button)

        header = self.table.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.Fixed)
        header.setSectionResizeMode(1, QHeaderView.Stretch)
        header.setSectionResizeMode(2, QHeaderView.Stretch)
        header.setSectionResizeMode(3, QHeaderView.Stretch)
        self.table.setColumnWidth(0, 70)

        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(30)

        self.group_button = QPushButton("Agrupar seleccionados")
        self.group_button.setEnabled(False)
        self.group_button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.group_button.clicked.connect(self._on_group_clicked)

        group_button_row = QHBoxLayout()
        group_button_row.addWidget(self.group_button)
        group_button_row.addStretch()

        root_layout = QVBoxLayout(self)
        root_layout.addLayout(client_row)
        root_layout.addWidget(self.info_label)
        root_layout.addWidget(self.table)
        root_layout.addLayout(group_button_row)
        root_layout.addStretch()

        self.router = Router()
        self.router.selected.connect(self._on_client_selected)
        self.router.items_loaded.connect(self._on_items_loaded)


    @Slot(dict, object)
    def _on_client_selected(self, data: dict, model):
        if model is ClientSmallPage.select_model:
            self._current_client_id = data["id"]
            self.router.handle(Message(instruction="load", model=Invoice))


    @Slot(list, object)
    def _on_items_loaded(self, items: list[dict], model):
        if model is not Invoice or self._current_client_id is None:
            return

        pending = [
            inv for inv in items
            if inv["client"]["id"] == self._current_client_id
            and inv["status"] == InvoiceStatus.ALBARAN.value
        ]

        self._albaranes = pending
        self._fill_table(pending)


    def _fill_table(self, invoices: list[dict]):
        self.table.blockSignals(True)
        self.table.setRowCount(0)

        for row, invoice in enumerate(invoices):
            self.table.insertRow(row)

            check_item = QTableWidgetItem()
            check_item.setFlags(Qt.ItemIsUserCheckable | Qt.ItemIsEnabled)
            check_item.setCheckState(Qt.Checked)
            self.table.setItem(row, 0, check_item)

            self.table.setItem(row, 1, QTableWidgetItem(invoice.get("invoice_number") or "—"))
            self.table.setItem(row, 2, QTableWidgetItem(str(invoice["date"])[:10]))
            self.table.setItem(row, 3, QTableWidgetItem(f"{invoice['total']:.2f} €"))

        self.table.blockSignals(False)

        self.info_label.setText(
            "Este cliente no tiene suficientes albaranes pendientes para agrupar."
            if invoices else
            "Selecciona un cliente para ver sus albaranes pendientes."
        )
        self._update_group_button()
        

    def _selected_ids(self) -> list[int]:
        return [
            self._albaranes[row]["id"]
            for row in range(self.table.rowCount())
            if self.table.item(row, 0).checkState() == Qt.Checked
        ]


    def _update_group_button(self, *_):
        self.group_button.setEnabled(len(self._selected_ids()) >= 2)


    def _on_group_clicked(self):
        ids = self._selected_ids()
        selected = [inv for inv in self._albaranes if inv["id"] in ids]

        confirm = DangerConfirmDialog(DANGER_CONFIRM_DIALOG.get('group_albaranes', "Acción peligrosa") ,self)
        if confirm.exec() != QDialog.Accepted:
            return

        merged = {}
        for invoice in selected:
            for item in invoice["items"]:
                key = (item["product_id"], item["unit_price"])
                merged[key] = merged.get(key, 0) + item["quantity"]

        items = [
            {
                "product_id": product_id,
                "quantity": quantity,
                "unit_price": unit_price,
                "total": round(quantity * unit_price, 2),
            }
            for (product_id, unit_price), quantity in merged.items()
        ]
        subtotal = round(sum(item["total"] for item in items), 2)

        new_invoice_data = {
            "client_id": self._current_client_id,
            "date": date.today(),
            "due_date": None,
            "subtotal": subtotal,
            "iva": 0,
            "discount": None,
            "payment_method": PaymentMethod.CASH,
            "total": subtotal,
            "status": InvoiceStatus.ALBARAN,
            "items": items,
        }

        self.router.handle(Message(instruction="create", data=new_invoice_data, model=Invoice))

        for invoice_id in ids:
            self.router.handle(Message(instruction="delete_group", data=invoice_id, model=Invoice))

        self.router.handle(Message(instruction="refresh"))

        self._current_client_id = None
        self._albaranes = []
        self.client_selector.reset(None)
        self.table.setRowCount(0)
        self.table.setVisible(False)
        self.info_label.setVisible(True)
        self.info_label.setText("Selecciona un cliente para ver sus albaranes pendientes.")