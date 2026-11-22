from PySide6.QtWidgets import (
    QWidget, QTableView, QAbstractItemView, QAbstractSpinBox,
    QVBoxLayout, QSizePolicy, QLabel, QToolButton, QLineEdit,
    QPushButton, QHeaderView, QHBoxLayout, QSpinBox
    )
from PySide6.QtCore import Signal, Slot, QPersistentModelIndex, Qt, QSize
from PySide6.QtGui import QIcon, QAction
from front.pages.tables import InvoiceItemsTableModel
from front.pages.small import ProductSmallPage
from src.router import Router
from validation.tools import fmt_euro
from front.assets.paths import resource_path


class InvoiceItemsField(QWidget):

    totals_changed = Signal(float)

    def __init__(self, items: list[dict] | None = None, editable=True):
        super().__init__()

        self.table_model = InvoiceItemsTableModel()
        self._create_table()
        self.items = items or []
        self._editing = editable
        self._row_widgets: list[tuple[QuantityCellWidget, DeleteCellWidget]] = []

        self.add_product_button = QPushButton("Añadir producto")
        self.add_product_button.setEnabled(editable)
        self.add_product_button.clicked.connect(self._open_product_selector)

        top_layout = QHBoxLayout()
        top_layout.addStretch()
        top_layout.addWidget(self.add_product_button)

        root_layout = QVBoxLayout(self)
        root_layout.addLayout(top_layout)
        root_layout.addWidget(self.table)

        self.router = Router()
        self.router.selected.connect(self._on_product_selected)

        self.table_model.dataChanged.connect(lambda *_: self._emit_totals())
        self.table_model.rowsRemoved.connect(lambda *_: self._emit_totals())


    def _create_table(self):
        self.table = QTableView()
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.table.setModel(self.table_model)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setObjectName("compactTable")

        header = self.table.horizontalHeader()
        product_col = self.table_model.COLUMNS.index("product_name")
        quantity_col = self.table_model.COLUMNS.index("quantity")
        price_col = self.table_model.COLUMNS.index("unit_price")
        total_col = self.table_model.COLUMNS.index("total")
        actions_col = self.table_model.COLUMNS.index("actions")

        header.setSectionResizeMode(product_col, QHeaderView.Stretch)
        for col in (quantity_col, price_col, total_col, actions_col):
            header.setSectionResizeMode(col, QHeaderView.Fixed)

        self.table.setColumnWidth(quantity_col, 150)
        self.table.setColumnWidth(price_col, 120)
        self.table.setColumnWidth(total_col, 120)
        self.table.setColumnWidth(actions_col, 50)

        self.table.verticalHeader().setVisible(False)
        self.table.verticalHeader().setDefaultSectionSize(30)
        self.table.setFixedHeight(350)


    def _add_items(self):
        for item in self.items:
            self.table_model.add_item(item)
            row = self.table_model.rowCount() - 1
            self._install_row_widgets(row)


    def _open_product_selector(self):
        small_page = ProductSmallPage()
        small_page.exec()


    @Slot(dict, object)
    def _on_product_selected(self, data: dict, model):
        if model is ProductSmallPage.select_model:

            self.table_model.add_item({
                "product_id": data["id"],
                "product_name": data["name"],
                "quantity": 1,
                "unit_price": data["price"],
                "total": round(data["price"], 2),
            })

            row = self.table_model.rowCount() - 1
            self._install_row_widgets(row)
            self._emit_totals()


    def _install_row_widgets(self, row: int):
        qty_idx = self.table_model.index(row, self.table_model.COLUMNS.index("quantity"))
        del_idx = self.table_model.index(row, self.table_model.COLUMNS.index("actions"))

        qty_cell = QuantityCellWidget(self.table_model, qty_idx)
        del_cell = DeleteCellWidget(self.table_model, del_idx)

        qty_cell.minus_btn.setVisible(self._editing)
        qty_cell.plus_btn.setVisible(self._editing)
        del_cell.setEnabled(self._editing)

        self.table.setIndexWidget(qty_idx, qty_cell)
        self.table.setIndexWidget(del_idx, del_cell)

        self._row_widgets.append((qty_cell, del_cell))


    def _emit_totals(self):
        items = self.table_model.items() or []
        subtotal = sum(item["total"] for item in items)
        self.totals_changed.emit(subtotal)


    def get_items(self) -> list[dict]:
        items = self.table_model.items()
        if items is not None:
            return [
                {k: v for k, v in item.items() if k != "product_name"}
                for item in items
            ]

        return None


    def get_items_for_display(self) -> list[dict]:
        return list(self.table_model.items())


    def set_editing(self, editing: bool):
        self._editing = editing
        self.add_product_button.setEnabled(editing)

        for qty_cell, del_cell in self._row_widgets:
            qty_cell.minus_btn.setVisible(editing)
            qty_cell.plus_btn.setVisible(editing)
            del_cell.setEnabled(editing)


    def reset_items(self, items: list[dict]):
        self.table_model.beginResetModel()
        self.table_model._items = []
        self.table_model.endResetModel()

        self._row_widgets = []
        self.items = items or []
        self._add_items()



class QuantityCellWidget(QWidget):
    def __init__(self, model: InvoiceItemsTableModel, index, parent=None):
        super().__init__(parent)
        self._model = model
        self._index = QPersistentModelIndex(index)

        self.qty_label = QLabel(alignment=Qt.AlignmentFlag.AlignCenter)
        self.qty_label.setObjectName("qtyValueLabel")
        self.minus_btn = QToolButton(text="−", autoRaise=True, objectName="qtyStepBtn")
        self.plus_btn = QToolButton(text="+", autoRaise=True, objectName="qtyStepBtn")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(2, 0, 2, 0)
        layout.setSpacing(2)
        layout.addWidget(self.minus_btn)
        layout.addWidget(self.qty_label)
        layout.addWidget(self.plus_btn)

        self.minus_btn.clicked.connect(lambda: self._change(-1))
        self.plus_btn.clicked.connect(lambda: self._change(1))
        self.refresh()


    def refresh(self):
        if self._index.isValid():
            item = self._model.item_at(self._index.row())
            self.qty_label.setText(str(item["quantity"]))
            self.minus_btn.setEnabled(item["quantity"] > 1)


    def _change(self, delta: int):
        if self._index.isValid():
            row = self._index.row()
            item = self._model.item_at(row)
            new_qty = max(1, item["quantity"] + delta)

            if new_qty != item["quantity"]:
                self._model.update_item(row, {
                    "quantity": new_qty,
                    "total": round(new_qty * item["unit_price"], 2),
                })
                self.refresh()



class DeleteCellWidget(QWidget):
    def __init__(self, model: InvoiceItemsTableModel, index, parent=None):
        super().__init__(parent)
        self._model = model
        self._index = QPersistentModelIndex(index)

        self.delete_btn = QToolButton(autoRaise=True, objectName="rowDeleteBtn")
        self.delete_btn.setIcon(QIcon(resource_path("front/assets/icons/trash_icon.png")))
        self.delete_btn.setIconSize(QSize(16, 16))
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(2, 0, 2, 0)
        layout.addWidget(self.delete_btn)

        self.delete_btn.clicked.connect(self._on_delete)

    def _on_delete(self):
        if self._index.isValid():
            self._model.remove_item(self._index.row())



class PercentAmountField(QWidget):

    def __init__(self, label_text: str, initial_percent: int = 0, initial_base: float = 0.0):
        super().__init__()

        self.label = QLabel(label_text)

        self.spin_box = QSpinBox()
        self.spin_box.setRange(0, 100)
        self.spin_box.setSuffix("%")
        self.spin_box.setValue(initial_percent)
        self.spin_box.setFixedWidth(70)

        self.amount_label = QLabel()
        self.amount_label.setObjectName("hint")

        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)
        layout.addWidget(self.label)
        layout.addWidget(self.spin_box)
        layout.addWidget(self.amount_label, alignment=Qt.AlignmentFlag.AlignRight)
        layout.addStretch()

        self._base = initial_base
        self.spin_box.valueChanged.connect(self._update_amount_label)
        self._update_amount_label(initial_percent)


    def _update_amount_label(self, percent: int):
        amount = round(self._base * (percent / 100), 2)
        self.amount_label.setText(fmt_euro(amount))


    def set_base(self, base: float):
        self._base = base
        self._update_amount_label(self.spin_box.value())


    def value(self) -> int:
        return self.spin_box.value()


    def amount(self) -> float:
        return round(self._base * (self.spin_box.value() / 100), 2)


    def setEnabled(self, enabled: bool):
        self.spin_box.setEnabled(enabled)

        if not enabled:
            self.spin_box.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.NoButtons)

        else:
            self.spin_box.setButtonSymbols(QAbstractSpinBox.ButtonSymbols.UpDownArrows)



class PasswordInput(QLineEdit):

    def _toggle_password_visibility(self):
        if self.echoMode() == QLineEdit.Password:
            self.setEchoMode(QLineEdit.Normal)
            self.toggle_pwd_action.setIcon(QIcon(resource_path("front/assets/icons/eye_open.png")))

        else:
            self.setEchoMode(QLineEdit.Password)
            self.toggle_pwd_action.setIcon(QIcon(resource_path("front/assets/icons/eye_closed.png")))

    def __init__(self):
        super().__init__()

        self.setMaxLength(255)
        self.setPlaceholderText("*")
        self.setEchoMode(QLineEdit.EchoMode.Password)
        self.setObjectName("passwordInput")

        self.toggle_pwd_action = QAction(self)
        self.toggle_pwd_action.setIcon(QIcon(resource_path("front/assets/icons/eye_closed.png")))
        self.toggle_pwd_action.setToolTip("Mostrar/ocultar contraseña")
        self.addAction(self.toggle_pwd_action, QLineEdit.TrailingPosition)
        self.toggle_pwd_action.triggered.connect(self._toggle_password_visibility)


    