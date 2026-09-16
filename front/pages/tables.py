from PySide6.QtCore import QAbstractTableModel, Qt, QModelIndex, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
    QPushButton, QTableView, QAbstractItemView, QHeaderView,
    QDialog, QLabel, QSpinBox, QFormLayout
)
from src.router import Router, Message
from database.models import Client, Product, User, Job, Operation
from front.assets.texts import SQLITE_MODEL
from front.small_widgets import Pricer

######################################CLIENT TABLE MODEL AND PAGE######################################

class BasePage(QWidget):

    model_cls = None
    model = None
    search_placeholder = "Buscar..."


    def __init__(self):
        super().__init__()
        self.router = Router()
        self.table_model = self.model_cls()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(self.search_placeholder)
        self.search_button = QPushButton("Buscar")
        self.search_button.clicked.connect(self._on_search)

        _success_signals = (
            "created", "updated", "deleted"
        )

        for signal in _success_signals:
            getattr(self.router, signal).connect(self._refresh)

        search_layout = QHBoxLayout()
        search_layout.addWidget(self.search_input)
        search_layout.addWidget(self.search_button)

        self.table = QTableView()
        self.table.setObjectName("dataTable")
        self.table.setModel(self.table_model)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.doubleClicked.connect(self._on_row_double_clicked)

        root_layout = QVBoxLayout(self)
        root_layout.addLayout(search_layout)
        root_layout.addWidget(self.table)

        self.router.items_loaded.connect(self._on_items_loaded)
        self.router.handle(Message(instruction="load", model=self.model))


    def _on_items_loaded(self, items: list, model: SQLITE_MODEL):
        if model is self.model:
            self.table_model.set_items(items)


    def _on_search(self):
        texto = self.search_input.text().strip()
        self.router.handle(Message(instruction="search", data=texto, model=self.model))


    def _on_row_double_clicked(self, index: QModelIndex):
        item = self.table_model.item_at(index.row())
        self.router.handle(Message(instruction="details", data=item, model=self.model))


    def _refresh(self):
        self.router.handle(Message(instruction="load", model=self.model))



class BaseTableModel(QAbstractTableModel):

    COLUMNS: list[str] = []
    HEADERS: list[str] = []

    def __init__(self):
        super().__init__()
        self._items: list[dict] = []


    def set_items(self, items: list[dict]):
        self.beginResetModel()
        self._items = [self._clear_nones(item) for item in items]
        self.endResetModel()


    def rowCount(self, parent=QModelIndex()):
        return len(self._items)


    def columnCount(self, parent=QModelIndex()):
        return len(self.COLUMNS)


    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid() or role != Qt.DisplayRole:
            return None

        item = self._items[index.row()]
        field = self.COLUMNS[index.column()]
        return str(item.get(field, ""))


    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role != Qt.DisplayRole:
            return None

        if orientation == Qt.Horizontal:
            return self.HEADERS[section]

        return str(section + 1)


    def item_at(self, row: int) -> dict:
        return self._items[row]


    @staticmethod
    def _clear_nones(data: dict) -> dict:
        return {
            k: ("" if v is None else v) for k, v in data.items()
        }

#####################################################################################
#############################CLIENT TABLE############################################
#####################################################################################

class ClientTableModel(BaseTableModel):
    COLUMNS = ["name", "city", "phone_number", "email", "nif"]
    HEADERS = ["Nombre", "Ciudad", "Teléfono", "Email", "NIF"]



class ClientsPage(BasePage):    
    model = Client
    model_cls = ClientTableModel
    search_placeholder = "Buscar cliente..."

#####################################################################################
#############################PRODUCT TABLE###########################################
#####################################################################################

class ProductTableModel(BaseTableModel):
    COLUMNS = ["name", "price", "description"]
    HEADERS = ["Nombre", "Precio", "Descripción"]



class ProductsPage(BasePage):
    model = Product
    model_cls = ProductTableModel
    search_placeholder = "Buscar producto..."

#####################################################################################
#############################USER TABLE##############################################
#####################################################################################

class UserTableModel(BaseTableModel):
    COLUMNS = ["name", "email"]
    HEADERS = ["Nombre", "Email"]



class UsersPage(BasePage):    
    model = User
    model_cls = UserTableModel
    search_placeholder = "Buscar cliente..."

    def __init__(self):
        super().__init__()
        for widget in (self.search_input, self.search_button):
            widget.setVisible(False)

#####################################################################################
#############################JOB TABLE###############################################
#####################################################################################

class JobTableModel(BaseTableModel):
    COLUMNS = ["client.name", "date", "budget", "notes"]
    HEADERS = ["Cliente", "Fecha", "Presupuesto", "Notas"]
    DONE_COLUMN = len(COLUMNS)

    job_toggled = Signal(int, bool)

    def columnCount(self, parent=QModelIndex()):
        return len(self.COLUMNS) + 1

    
    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role != Qt.DisplayRole:
            return None

        if orientation == Qt.Horizontal:
            if section == self.DONE_COLUMN:
                return "Estado"

            return self.HEADERS[section]

        return str(section + 1)


    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid():
            return None

        item = self._items[index.row()]

        if index.column() == self.DONE_COLUMN:
            if role == Qt.CheckStateRole:
                return Qt.Checked if item.get("done") else Qt.Unchecked

            if role == Qt.DisplayRole:
                return "Completado" if item.get("done") else "Pendiente"

            return None

        if role == Qt.DisplayRole:
            field = self.COLUMNS[index.column()]
            value = item

            for part in field.split("."):
                value = value.get(part, "") if isinstance(value, dict) else value

            if value is None:
                return ""

            return str(value)

        return None


    def flags(self, index):
        base_flags = super().flags(index)

        if index.column() == self.DONE_COLUMN:
            return base_flags | Qt.ItemIsUserCheckable

        return base_flags


    def setData(self, index, value, role=Qt.EditRole):
        if index.column() == self.DONE_COLUMN and role == Qt.CheckStateRole:
            item = self._items[index.row()]
            item["done"] = (value == Qt.Checked.value)

            self.dataChanged.emit(index, index, [Qt.CheckStateRole])
            self.job_toggled.emit(item["id"], item["done"])
            return True

        return False



class PendingJobsPage(BasePage):
    model = Job
    model_cls = JobTableModel
    search_placeholder = "Buscar trabajo..."


    def __init__(self):
        super().__init__()
        self.table_model.job_toggled.connect(self._on_job_toggled)


    def _on_items_loaded(self, items: list, model):
        if model is self.model:
            pending = [job for job in items if not job.get("done")]
            self.table_model.set_items(pending)


    def _on_job_toggled(self, job_id: int, done: bool):
        self.router.handle(Message(
            instruction="update",
            data={"id": job_id, "done": done},
            model=self.model
        ))

        if done:
            self._refresh()

#####################################################################################
#############################OPERATION TABLE#########################################
#####################################################################################

class OperationTableModel(BaseTableModel):
    COLUMNS = ["date", "user_id", "description"]
    HEADERS = ["Fecha", "Usuario.id", "Descripción"]



class OperationsPage(BasePage):    
    model = Operation
    model_cls = OperationTableModel

#####################################################################################
#############################INVOICE ITEMS TABLE#####################################
#####################################################################################

class InvoiceItemsTableModel(QAbstractTableModel):

    COLUMNS = ["product_name", "quantity", "unit_price", "total", "actions"]
    HEADERS = ["Producto", "Cantidad", "Precio", "Total", ""]
    CENTERED_COLUMNS = {"unit_price", "total"}

    def __init__(self):
        super().__init__()
        self._items: list[dict] = []


    def rowCount(self, parent=QModelIndex()):
        return len(self._items)


    def columnCount(self, parent=QModelIndex()):
        return len(self.COLUMNS)


    def data(self, index, role=Qt.DisplayRole):
        if not index.isValid():
            return None

        item = self._items[index.row()]
        field = self.COLUMNS[index.column()]

        if role == Qt.DisplayRole:
            return str(item.get(field, ""))

        if role == Qt.TextAlignmentRole and field in self.CENTERED_COLUMNS:
            return Qt.AlignmentFlag.AlignCenter

        return None


    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role != Qt.DisplayRole:
            return None

        if orientation == Qt.Horizontal:
            return self.HEADERS[section]

        return str(section + 1)


    def add_item(self, item: dict):
        row = len(self._items)
        self.beginInsertRows(QModelIndex(), row, row)
        self._items.append(item)
        self.endInsertRows()


    def remove_item(self, row: int):
        if not (0 <= row < len(self._items)):
            return

        self.beginRemoveRows(QModelIndex(), row, row)
        self._items.pop(row)
        self.endRemoveRows()


    def items(self) -> list[dict]:
        return list(self._items)


    def update_item(self, row: int, values: dict):
        if not (0 <= row < len(self._items)):
            return

        self._items[row].update(values)

        top_left = self.index(row, 0)
        bottom_right = self.index(row, self.columnCount() - 1)
        self.dataChanged.emit(top_left, bottom_right)


    def item_at(self, row: int) -> dict:
        return self._items[row]



class InvoiceItemDetailDialog(QDialog):

    def __init__(self, item: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Detalle del producto")
        self.setFixedSize(320, 220)
        self.item = item

        self.deleted = False
        self._editing = False

        self._create()
        self._connect()
        self._build()


    def _create(self):
        self.product_label = QLabel(self.item["product_name"])

        self.quantity_input = QSpinBox()
        self.quantity_input.setMinimum(1)
        self.quantity_input.setMaximum(999999)
        self.quantity_input.setValue(self.item["quantity"])
        self.quantity_input.setEnabled(False)

        self.unit_price_input = Pricer()
        self.unit_price_input.setValue(self.item["unit_price"])
        self.unit_price_input.setEnabled(False)

        self.product_layout = QHBoxLayout()
        self.quantity_layout = QHBoxLayout()
        self.price_layout = QHBoxLayout()
        self.form_layout = QFormLayout()
        self.actions_layout = QHBoxLayout()
        self.root_layout = QVBoxLayout(self)

        self.edit_button = QPushButton("Editar")
        self.edit_button.setObjectName("topBarBtn")

        self.remove_button = QPushButton("Quitar")
        self.remove_button.setObjectName("warning")


    def _build(self):
        for layout, items in zip(
            (
                self.product_layout, self.quantity_layout, self.price_layout
            ), 
            (
                ("Producto", self.product_label),
                ("Cantidad", self.quantity_input),
                ("Precio", self.unit_price_input)
            )
        ):
            layout.setContentsMargins(2, 2, 2, 2)
            layout.setSpacing(4)
            label = items[0]
            widget = items[1]

            self._make_row(layout, label, widget)
            self.form_layout.addRow(layout)

        self.actions_layout.addWidget(self.edit_button)
        self.actions_layout.addStretch()
        self.actions_layout.addWidget(self.remove_button)

        self.root_layout.addLayout(self.form_layout)
        self.root_layout.addLayout(self.actions_layout)


    def _connect(self):
        self.edit_button.clicked.connect(self._on_edit_or_save)
        self.remove_button.clicked.connect(self._on_remove)

        
    @staticmethod
    def _make_row(layout: QHBoxLayout, label: str, widget: QWidget):
        layout.addWidget(QLabel(f"{label}"))
        layout.addStretch()
        layout.addWidget(widget)


    def _on_edit_or_save(self):
        if self._editing:
            self._editing = False
            self.quantity_input.setEnabled(False)
            self.unit_price_input.setEnabled(False)
            self.accept()

        else:
            self._editing = True
            self.edit_button.setText("Guardar")
            self.quantity_input.setEnabled(True)
            self.unit_price_input.setEnabled(True)


    def _on_remove(self):
        self.deleted = True
        self.accept()


    def get_values(self) -> dict:
        quantity = self.quantity_input.value()
        unit_price = self.unit_price_input.value()

        return {
            "quantity": quantity,
            "unit_price": unit_price,
            "total": round(quantity * unit_price, 2),
        }