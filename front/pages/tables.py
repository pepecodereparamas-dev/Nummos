from PySide6.QtCore import QAbstractTableModel, Qt, QModelIndex, Signal
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QCheckBox,
    QPushButton, QTableView, QAbstractItemView, QHeaderView,
    QDialog, QLabel, QSpinBox, QFormLayout, QComboBox
)
from src.router import Router, Message
from database.models import Client, Product, User, Job, Operation, Invoice, InvoiceStatus
from front.assets.texts import SQLITE_MODEL
from front.small_widgets import Pricer
from validation.tools import fmt_euro
from datetime import datetime

######################################CLIENT TABLE MODEL AND PAGE######################################

class BasePage(QWidget):

    model_cls = None
    model = None
    search_placeholder = "Buscar..."


    def __init__(self):
        super().__init__()
        self.router = Router()
        self.table_model: BaseTableModel = self.model_cls()

        self._create()
        self._connect()
        self._build()

        self.router.handle(Message(instruction="load", model=self.model))


    def _create(self):
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(self.search_placeholder)

        self.search_button = QPushButton("Buscar")

        self.search_layout = QHBoxLayout()

        self.table = QTableView()
        self.table.setObjectName("dataTable")
        self.table.setModel(self.table_model)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.horizontalHeader()

        self.root_layout = QVBoxLayout(self)


    def _connect(self):
        self.search_button.clicked.connect(self._on_search)

        _success_signals = (
                    "created", "updated", "deleted"
                )

        for signal in _success_signals:
            getattr(self.router, signal).connect(self._refresh)

        self.table.doubleClicked.connect(self._on_row_double_clicked)
        self.router.items_loaded.connect(self._on_items_loaded)


    def _build(self):
        self.search_layout.addWidget(self.search_input)
        self.search_layout.addWidget(self.search_button)

        self.root_layout.addLayout(self.search_layout)
        self.root_layout.addWidget(self.table)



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
    LEFT_ALIGNED_FIELDS = {"client", "product_name", "name", "email"}

    def __init__(self):
        super().__init__()
        self._items: list[dict] = []
        self._original_items = []

    def set_items(self, items: list[dict]):
        self.beginResetModel()

        sorted_items = sorted(
            items, 
            key=lambda x: (x.get('date'), x.get("id", 0)), 
            reverse=True
        )

        self._original_items = sorted_items
        cleared_items = [self._clear_nones(item) for item in sorted_items]
        self._items = self._filtered_items(cleared_items)

        self.endResetModel()


    @staticmethod
    def _filtered_items(items: list[dict]) -> list[dict]:
        for item in items:
            for k, v in item.items():

                match k:
                    case "subtotal"|"total"|"unit_price"|"price"|"budget":
                        if v:
                            item[k] = fmt_euro(v)

                    case "date" | "due_date":
                        if v:
                            parsed = datetime.fromisoformat(v)
                            item[k] = parsed.strftime("%d/%m/%Y")

                    case "client":
                        item[k] = v["name"] if v else ""        

        return items
        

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

        if role == Qt.TextAlignmentRole:
            if field in self.LEFT_ALIGNED_FIELDS:
                return Qt.AlignLeft | Qt.AlignVCenter
            return Qt.AlignCenter

        return None


    def headerData(self, section, orientation, role=Qt.DisplayRole):
        if role != Qt.DisplayRole:
            return None

        if orientation == Qt.Horizontal:
            return self.HEADERS[section]

        return str(section + 1)


    def item_at(self, row: int) -> dict:
        return self._original_items[row]


    @staticmethod
    def _clear_nones(data: dict) -> dict:
        return {
            k: ("" if not v else v) for k, v in data.items()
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



class JobsPage(BasePage):
    model = Job
    model_cls = JobTableModel
    search_placeholder = "Buscar trabajo..."


    def __init__(self):
        self._items = []
        super().__init__()


    def _create(self):
        super()._create()

        self.check_pendings = QCheckBox("Ver trabajos pendientes.")
        self.check_pendings.setChecked(False)


    def _connect(self):
        super()._connect()

        self.check_pendings.toggled.connect(self._change_check_state)
        self.table_model.job_toggled.connect(self._on_job_toggled)


    def _build(self):
        self.search_layout.addWidget(self.search_input)
        self.search_layout.addWidget(self.search_button)

        self.check_search_layout = QHBoxLayout()
        self.check_search_layout.addWidget(self.check_pendings)
        self.check_search_layout.addLayout(self.search_layout)

        self.root_layout.addLayout(self.check_search_layout)
        self.root_layout.addWidget(self.table)


    def _change_check_state(self, checked: bool):
        if checked:
            self.check_pendings.setText("Ver todos los trabajos.")
            self.table_model.set_items(
                [item for item in self._items if not item.get("done")]
            )
        else:
            self.check_pendings.setText("Ver trabajos pendientes.")
            self.table_model.set_items(self._items)
            


    def _on_items_loaded(self, items: list, model):
        if model is self.model:
            self._items = items
            self.table_model.set_items(self._items)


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
    CENTERED_COLUMNS = {"quantity", "unit_price", "total"}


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
            if field in ("quantity", "actions"):
                return None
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
        items_list = list(self._items)
        return items_list if len(items_list) > 0 else None


    def update_item(self, row: int, values: dict):
        if not (0 <= row < len(self._items)):
            return

        self._items[row].update(values)

        top_left = self.index(row, 0)
        bottom_right = self.index(row, self.columnCount() - 1)
        self.dataChanged.emit(top_left, bottom_right)


    def item_at(self, row: int) -> dict:
        return self._items[row]

#####################################################################################
#############################GENERIC INVOICE TABLE###################################
#####################################################################################

class InvoiceTableModel(BaseTableModel):
    COLUMNS = ["invoice_number", "client", "date", "total", "status"]
    HEADERS = ["Nº Factura", "Cliente", "Fecha", "Importe", "Estado"]



class InvoicePage(BasePage):
    model = Invoice
    model_cls = InvoiceTableModel

    show_status_selector = True
    default_status: InvoiceStatus | None = None
    _SELECTABLE_STATUS = [s for s in InvoiceStatus if s != InvoiceStatus.ALBARAN]

    def __init__(self):
        self._invoice_status = self.default_status
        super().__init__()

    def _create(self):
        super()._create()

        if self.show_status_selector:
            self.status_combo = QComboBox()
            self.status_combo.blockSignals(True)
            self.status_combo.setPlaceholderText("Selecciona un estado...")
            for status in self._SELECTABLE_STATUS:
                self.status_combo.addItem(status.value, status)
            self.status_combo.blockSignals(False)

            self.combo_search_layout = QHBoxLayout()
            self.combo_search_layout.setContentsMargins(2, 2, 2, 2)


    def _connect(self):
        super()._connect()

        if self.show_status_selector:
            self.status_combo.currentIndexChanged.connect(self._on_status_changed)


    def _build(self):
        if self.show_status_selector:
            self.search_layout.addWidget(self.search_input)
            self.search_layout.addWidget(self.search_button)

            self.combo_search_layout.addWidget(self.status_combo)
            self.combo_search_layout.addLayout(self.search_layout)

            self.root_layout.addLayout(self.combo_search_layout)
            self.root_layout.addWidget(self.table)

        else:
            super()._build()


    def _on_status_changed(self, index: int):
        self._invoice_status = self.status_combo.itemData(index)
        self._refresh()


    def _on_items_loaded(self, items: list[dict], model: SQLITE_MODEL):
        if model is self.model:

            if self._invoice_status is None:
                invoices = [
                        invoice for invoice in items
                        if invoice.get("status") != InvoiceStatus.ALBARAN.value
                    ]
                self.table_model.set_items(invoices)

            else:
                invoices = [
                    invoice for invoice in items
                    if invoice.get("status") == self._invoice_status.value
                ]
                self.table_model.set_items(invoices)

#####################################################################################
#############################ALBARAN INVOICE PAGE####################################
#####################################################################################

class AlbaranInvoicePage(InvoicePage):
    default_status = InvoiceStatus.ALBARAN
    show_status_selector = False