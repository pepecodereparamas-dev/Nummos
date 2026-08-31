from PySide6.QtWidgets import QWidget, QVBoxLayout, QTableWidget, QTableWidgetItem, QHeaderView
from front.assets.texts import FIELDS_ES


class ClientTable(QWidget):

    def __init__(self, clients: list[dict]):
        super().__init__()

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)

        self.table = QTableWidget()
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)

        layout.addWidget(self.table)

        self._populate(clients)

    def _populate(self, clients: list[dict]):
        if not clients:
            return

        columns = list(clients[0].keys())
        self.table.setColumnCount(len(columns))
        self.table.setHorizontalHeaderLabels([FIELDS_ES.get(c, c) for c in columns])
        self.table.setRowCount(len(clients))

        for row, client in enumerate(clients):
            for col, key in enumerate(columns):
                value = client.get(key)
                item = QTableWidgetItem(str(value) if value is not None else "—")
                self.table.setItem(row, col, item)