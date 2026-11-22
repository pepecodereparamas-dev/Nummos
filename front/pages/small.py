from PySide6.QtCore import (
    QAbstractTableModel, Qt, QTimer,
    QModelIndex, Slot, QSize
    )
from PySide6.QtWidgets import (
    QVBoxLayout, QHBoxLayout, QLineEdit,  
    QPushButton, QTableView, QDialog,
    QAbstractItemView, QHeaderView, 
    QSizePolicy, QLabel, QCheckBox, QWidget
)
from PySide6.QtGui import QIcon
from src.router import Router, Message
from database.models import Client, Product
from front.assets.texts import SQLITE_MODEL

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QIcon
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QToolButton, QStackedWidget, QSizePolicy
)
from front.small_widgets import Calendar
from front.assets.paths import resource_path


class OptionalDateField(QWidget):

    def __init__(self, label: str, placeholder: str = "Sin fecha"):
        super().__init__()

        self.field_label = QLabel(label)

        self.placeholder_btn = QToolButton()
        self.placeholder_btn.setText(placeholder)
        self.placeholder_btn.setObjectName("optionalDatePlaceholder")
        self.placeholder_btn.setAutoRaise(True)
        self.placeholder_btn.clicked.connect(self._activate)

        self.date_input = Calendar()

        self.clear_btn = QToolButton()
        self.clear_btn.setIcon(QIcon(resource_path("front/assets/icons/close_icon.png")))
        self.clear_btn.setObjectName("rowDeleteBtn")
        self.clear_btn.setAutoRaise(True)
        self.clear_btn.clicked.connect(self._clear)

        value_row = QHBoxLayout()
        value_row.setContentsMargins(0, 0, 0, 0)
        value_row.setSpacing(4)
        value_row.addWidget(self.date_input)
        value_row.addWidget(self.clear_btn)

        self.value_widget = QWidget()
        self.value_widget.setObjectName("spacer")
        self.value_widget.setLayout(value_row)

        self.stack = QStackedWidget()
        self.stack.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.stack.addWidget(self.placeholder_btn)
        self.stack.addWidget(self.value_widget)

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(2)
        root_layout.addWidget(self.field_label)
        root_layout.addWidget(self.stack)


    def _activate(self):
        self.stack.setCurrentIndex(1)


    def _clear(self):
        self.stack.setCurrentIndex(0)


    def is_set(self) -> bool:
        return self.stack.currentIndex() == 1


    def value(self):
        return self.date_input.date().toPython() if self.is_set() else None


    def set_value(self, value):
        if value:
            day = value.split("T")[0] if isinstance(value, str) else value
            self.date_input.setDate(self.date_input.date().fromString(str(day), "yyyy-MM-dd"))
            self.stack.setCurrentIndex(1)
        else:
            self.stack.setCurrentIndex(0)

######################################DANGER CONFIRM DIALOG######################################

class DangerConfirmDialog(QDialog):
    def __init__(self, dialog: str, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Confirmar acción peligrosa")
        self.setFixedSize(400, 200)

        self.remaining_seconds = 5

        layout = QVBoxLayout(self)

        self.msg_label = QLabel(dialog, self)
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

class RelationSelector(QWidget):

    def __init__(self, small_page_cls, initial_item: dict | None = None):
        super().__init__()
        self.small_page_cls = small_page_cls
        self.selected_item = initial_item or {}

        self.root_layout = QHBoxLayout(self)
        self.root_layout.setContentsMargins(4, 4, 4, 4)
        self.root_layout.setSpacing(4)

        self.line_edit = QLineEdit()
        self.line_edit.setObjectName("clientSelect")
        self.line_edit.setReadOnly(True)

        size_hint = self.line_edit.sizeHint().height()

        self.add_button = QPushButton()
        self.add_button.setObjectName("iconBtn")
        self.add_button.setFlat(True)
        self.add_button.setFixedSize(size_hint, size_hint)
        self.add_button.setIcon(QIcon(resource_path("front/assets/icons/plus_icon.png")))
        self.add_button.setIconSize(QSize(size_hint - 4, size_hint - 4))

        self.line_layout = QHBoxLayout()
        self.line_layout.setContentsMargins(0, 0, 0, 0)
        self.line_layout.setSpacing(0)
        self.line_layout.addWidget(self.add_button)
        self.line_layout.addWidget(self.line_edit)

        self.select_button = QPushButton("Seleccionar")
        self.select_button.setObjectName("relationSelectBtn")
        self.select_button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.select_button.setFixedHeight(size_hint)
        self.select_button.clicked.connect(self._open_selector)

        self.root_layout.addLayout(self.line_layout)
        self.root_layout.addWidget(self.select_button)

        self._update_text()

        self.router = Router()
        self.router.selected.connect(self._on_selected)
        self.add_button.clicked.connect(self._add)


    def _update_text(self):
        self.line_edit.setText(self.selected_item.get("name", ""))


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


    def _add(self):
        self.router.handle(Message(instruction="open_page", data="Clientes::Nuevo cliente"))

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