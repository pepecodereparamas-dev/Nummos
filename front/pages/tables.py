from PySide6.QtCore import QAbstractTableModel, Qt, QModelIndex, Signal, QDate
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit,
    QPushButton, QTableView, QAbstractItemView, QHeaderView
)
from src.router import Router, Message
from database.models import Client, Product, User, Job
from front.assets.texts import SQLITE_MODEL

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
        self._items = items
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