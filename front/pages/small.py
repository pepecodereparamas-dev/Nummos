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
from database.models import Client, Product
from front.assets.texts import SQLITE_MODEL, DANGER_CONFIRM_DIALOG
from PySide6.QtCore import QTimer
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, 
    QCheckBox, QPushButton
)


class DangerConfirmDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Confirmar acción peligrosa")
        self.setFixedSize(400, 200)

        self.remaining_seconds = 5

        layout = QVBoxLayout(self)

        self.msg_label = QLabel(DANGER_CONFIRM_DIALOG, self)
        self.msg_label.setWordWrap(True)
        layout.addWidget(self.msg_label)

        self.checkbox = QCheckBox(
            f"Entiendo las consecuencias ({self.remaining_seconds}s)", self
        )
        self.checkbox.setEnabled(False)
        self.checkbox.toggled.connect(self._on_checkbox_toggled)
        layout.addWidget(self.checkbox)

        btn_layout = QHBoxLayout()
        self.btn_si = QPushButton("Sí", self)
        self.btn_no = QPushButton("No", self)

        self.btn_si.setEnabled(False)
        self.btn_no.setEnabled(False)

        self.btn_si.clicked.connect(self.accept)
        self.btn_no.clicked.connect(self.reject)

        btn_layout.addStretch()
        btn_layout.addWidget(self.btn_si)
        btn_layout.addWidget(self.btn_no)
        layout.addLayout(btn_layout)

        self.timer = QTimer(self)
        self.timer.setInterval(1000)
        self.timer.timeout.connect(self._update_timer)
        self.timer.start()


    def _update_timer(self):
        self.remaining_seconds -= 1

        if self.remaining_seconds > 0:
            self.checkbox.setText(f"Entiendo las consecuencias ({self.remaining_seconds}s)")

        else:
            self.timer.stop()
            self.checkbox.setText("Entiendo las consecuencias")
            self.checkbox.setEnabled(True)


    def _on_checkbox_toggled(self, checked: bool):
        self.btn_si.setEnabled(checked)
        self.btn_no.setEnabled(checked)

######################################RELATION SELECTOR######################################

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
    title_type = ""

    def __init__(self):
        super().__init__()
        self.setWindowTitle(f"Selecciona un {self.title_type}:")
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
        self.accept()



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
    title_type = "cliente"

#####################################################################################
#############################PRODUCT SMALL TABLE#####################################
#####################################################################################

class ProductSmallTable(SmallTableModel):
    COLUMNS = [
        "name", "price"
    ]
    HEADERS =[
        "Nombre", "Precio"
    ]


class ProductSmallPage(SmallPage):
    model_cls = ProductSmallTable
    select_model = Product
    search_placeholder = "Buscar producto..."
    title_type = "producto"