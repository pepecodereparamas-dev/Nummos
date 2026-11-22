from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLineEdit, QPushButton,
    QTableWidget, QTableWidgetItem, QHeaderView, QLabel
)
from PySide6.QtCore import Qt
from database.models import Client, Product, Invoice, Job, User
from src.router import Router, Message
from validation.tools import fmt_euro

_SEARCH_MODELS = (Client, Product, Invoice, Job, User)

_TYPE_LABELS = {
    Client: "Cliente",
    Product: "Producto",
    Invoice: "Factura",
    Job: "Trabajo",
    User: "Usuario",
}


def _fmt_date(iso_date: str | None) -> str:
    if not iso_date:
        return ""
    
    return iso_date.split("T")[0]


def _row_for_client(data: dict) -> tuple[str, str]:
    name = data.get("name", "")
    detail = f"NIF {data.get('nif', '')} · {data.get('city', '')}"
    return name, detail


def _row_for_product(data: dict) -> tuple[str, str]:
    name = data.get("name", "")
    detail = fmt_euro(data.get("price", 0))
    return name, detail


def _row_for_invoice(data: dict) -> tuple[str, str]:
    number = data.get("invoice_number") or "(sin nº)"
    status = data.get("status", "")
    client_name = (data.get("client") or {}).get("name", "")
    detail = f"{status} · {fmt_euro(data.get('total', 0))} · {client_name}"
    return number, detail


def _row_for_job(data: dict) -> tuple[str, str]:
    date_str = _fmt_date(data.get("date"))
    client_name = (data.get("client") or {}).get("name", "")
    done = "Completado" if data.get("done") else "Pendiente"
    detail = f"{client_name} · {done}"
    return date_str, detail


def _row_for_user(data: dict) -> tuple[str, str]:
    name = data.get("name", "")
    detail = data.get("email", "")
    return name, detail


_ROW_BUILDERS = {
    Client: _row_for_client,
    Product: _row_for_product,
    Invoice: _row_for_invoice,
    Job: _row_for_job,
    User: _row_for_user,
}


class SearchDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Buscar")
        self.setMinimumSize(600, 440)

        self.router = Router()
        self._pending_models: set = set()
        self._row_data: list[tuple[type, dict]] = []

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(16, 16, 16, 16)
        root_layout.setSpacing(10)

        search_row = QHBoxLayout()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText(
            "Buscar clientes, facturas, productos, trabajos, usuarios..."
        )
        self.search_input.returnPressed.connect(self._on_search)

        self.search_button = QPushButton("Buscar")
        self.search_button.clicked.connect(self._on_search)

        search_row.addWidget(self.search_input)
        search_row.addWidget(self.search_button)
        root_layout.addLayout(search_row)

        self.status_label = QLabel("Escribe algo y pulsa Buscar, o Intro.")
        self.status_label.setStyleSheet("font-size: 11px;")
        root_layout.addWidget(self.status_label)

        self.table = QTableWidget(0, 3)
        self.table.setObjectName("compactTable")
        self.table.setHorizontalHeaderLabels(["Tipo", "Nombre / Número", "Detalle"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.Stretch)
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setSelectionMode(QTableWidget.SingleSelection)
        self.table.cellDoubleClicked.connect(self._on_row_double_clicked)

        root_layout.addWidget(self.table, 1)

        self.router.items_loaded.connect(self._on_items_loaded)
        self.search_input.setFocus()


    def _on_search(self):
        query = self.search_input.text().strip()

        self.table.setRowCount(0)
        self._row_data.clear()

        if query:
            self.status_label.setText("Buscando...")
            self._pending_models = set(_SEARCH_MODELS)

            for model in _SEARCH_MODELS:
                self.router.handle(Message(instruction="search", data=query, model=model))
                self.router.handle(Message(instruction="refresh"))

        else:
            self.status_label.setText("Escribe algo y pulsa Buscar, o Intro.")
            self._pending_models = set()


    def _on_items_loaded(self, items: list, model):
        if model in self._pending_models:
            self._pending_models.discard(model)
            builder = _ROW_BUILDERS.get(model)

            if builder is not None:
                for item in items:
                    name_col, detail_col = builder(item)
                    self._add_row(model, item, name_col, detail_col)

            if not self._pending_models:
                total = self.table.rowCount()
                result = "resultado encontrado" if total == 1 else "resultados encontrados"
                self.status_label.setText(f"{total} {result}.")


    def _add_row(self, model, data: dict, name_col: str, detail_col: str):
        row = self.table.rowCount()
        self.table.insertRow(row)

        self.table.setItem(row, 0, QTableWidgetItem(_TYPE_LABELS.get(model, model.__name__)))
        self.table.setItem(row, 1, QTableWidgetItem(str(name_col)))
        self.table.setItem(row, 2, QTableWidgetItem(str(detail_col)))

        self._row_data.append((model, data))


    def _on_row_double_clicked(self, row: int, _column: int):
        if (0 <= row < len(self._row_data)):
            model, data = self._row_data[row]
            self.router.handle(Message(instruction="details", data=data, model=model))
            self.accept()