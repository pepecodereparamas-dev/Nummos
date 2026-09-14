from PySide6.QtCore import (
    QAbstractTableModel, Qt, 
    QModelIndex, Slot, QObject
    )
from PySide6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLineEdit,  
    QPushButton, QTableView, QDialog,
    QAbstractItemView, QHeaderView
)
from src.router import Router, Message
from database.models import Client, Product, User
from front.assets.texts import SQLITE_MODEL



class RelationSelector(QObject):

    def __init__(self, small_page_cls, initial_item: dict | None = None):
        super().__init__()
        self.small_page_cls = small_page_cls
        self.selected_item = initial_item or {}

        self.line_edit = QLineEdit()
        self.line_edit.setObjectName("clientSelect")
        self.line_edit.setReadOnly(True)

        self.select_button = QPushButton("Seleccionar")
        self.select_button.setEnabled(False)
        self.select_button.clicked.connect(self._open_selector)

        self._update_text()

        self.router = Router()
        self.router.selected.connect(self._on_selected)


    def _update_text(self):
        self.line_edit.setText(self.selected_item.get("name", ""))


    def setEnabled(self, enabled: bool):
        self.select_button.setEnabled(enabled)


    def _open_selector(self):
        small_page: SmallPage = self.small_page_cls()
        small_page.exec()


    @Slot(dict, object)
    def _on_selected(self, data: dict, model):
        if model is self.small_page_cls.select_model:
            self.selected_item = data
            self._update_text()


    def selected_id(self):
        return self.selected_item.get("id")


    def reset(self, item: dict | None):
        self.selected_item = item or {}
        self._update_text()

######################################CLIENT TABLE MODEL AND PAGE######################################

class SmallPage(QDialog):

    page_height = 500
    page_width = 500
    model_cls = None
    select_model = None
    search_placeholder = "Buscar..."

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Selecciona un cliente:")
        self.resize(self.page_width, self.page_height)
        self.setFixedSize(self.page_width, self.page_height)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)

        self.router = Router()
        self.table_model = self.model_cls()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(self.search_placeholder)
        self.search_button = QPushButton("Buscar")
        self.search_button.clicked.connect(self._on_search)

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
        self.router.handle(Message(instruction="load", model=self.select_model))


    def _on_items_loaded(self, items: list, model: SQLITE_MODEL):
        if model is self.select_model:
            self.table_model.set_items(items)


    def _on_search(self):
        texto = self.search_input.text().strip()
        self.router.handle(Message(instruction="search", data=texto, model=self.select_model))


    def _on_row_double_clicked(self, index: QModelIndex):
        item = self.table_model.item_at(index.row())
        self.router.handle(Message(instruction="selected", data=item, model=self.select_model))
        self.deleteLater()



class SmallTableModel(QAbstractTableModel):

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
#############################CLIENT SMALL TABLE######################################
#####################################################################################

class ClientSmallTable(SmallTableModel):
    COLUMNS = [
        "name", "phone_number"
    ]
    HEADERS =[
        "Nombre", "Teléfono"
    ]


class ClientSmallPage(SmallPage):
    model_cls = ClientSmallTable
    select_model = Client
    search_placeholder = "Buscar cliente..."

