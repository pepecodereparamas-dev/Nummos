from PySide6.QtWidgets import (
    QWidget, QTableView, QAbstractItemView, 
    QVBoxLayout, QSizePolicy, QLabel, QToolButton, 
    QPushButton, QHeaderView, QHBoxLayout
    )
from PySide6.QtCore import Signal, Slot, QPersistentModelIndex, Qt, QSize
from PySide6.QtGui import QIcon
from front.pages.tables import InvoiceItemsTableModel
from front.pages.small import ProductSmallPage
from src.router import Router


class InvoiceItemsField(QWidget):

    totals_changed = Signal(float)

    def __init__(self):
        super().__init__()

        self.table_model = InvoiceItemsTableModel()

        self.table = QTableView()
        self.table.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.table.setModel(self.table_model)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)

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

        self.add_product_button = QPushButton("Añadir producto")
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


    def _open_product_selector(self):
        small_page = ProductSmallPage()
        small_page.exec()


    @Slot(dict, object)
    def _on_product_selected(self, data: dict, model):
        if model is not ProductSmallPage.select_model:
            return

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

        self.table.setIndexWidget(qty_idx, QuantityCellWidget(self.table_model, qty_idx))
        self.table.setIndexWidget(del_idx, DeleteCellWidget(self.table_model, del_idx))


    def _emit_totals(self):
        subtotal = sum(item["total"] for item in self.table_model.items())
        self.totals_changed.emit(subtotal)


    def get_items(self) -> list[dict]:
        return [
            {k: v for k, v in item.items() if k != "product_name"}
            for item in self.table_model.items()
        ]



class QuantityCellWidget(QWidget):
    def __init__(self, model: InvoiceItemsTableModel, index, parent=None):
        super().__init__(parent)
        self._model = model
        self._index = QPersistentModelIndex(index)

        self.qty_label = QLabel(alignment=Qt.AlignmentFlag.AlignCenter)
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
        if not self._index.isValid():
            return
        item = self._model.item_at(self._index.row())
        self.qty_label.setText(str(item["quantity"]))
        self.minus_btn.setEnabled(item["quantity"] > 1)

    def _change(self, delta: int):
        if not self._index.isValid():
            return
        row = self._index.row()
        item = self._model.item_at(row)
        new_qty = max(1, item["quantity"] + delta)
        if new_qty == item["quantity"]:
            return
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
        self.delete_btn.setIcon(QIcon("front/assets/icons/trash_icon.png"))
        self.delete_btn.setIconSize(QSize(16, 16))
        
        layout = QHBoxLayout(self)
        layout.setContentsMargins(2, 0, 2, 0)
        layout.addWidget(self.delete_btn)

        self.delete_btn.clicked.connect(self._on_delete)

    def _on_delete(self):
        if self._index.isValid():
            self._model.remove_item(self._index.row())