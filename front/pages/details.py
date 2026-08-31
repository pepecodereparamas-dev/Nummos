from PySide6.QtWidgets import QWidget, QFormLayout, QLabel
from front.assets.texts import FIELDS_ES


class ClientDetail(QWidget):

    def __init__(self, client: dict):
        super().__init__()

        self.form_layout = QFormLayout(self)
        self.form_layout.setContentsMargins(10, 10, 10, 10)
        self.form_layout.setSpacing(6)

        self._populate(client)

    def _populate(self, client: dict):
        for key, value in client.items():
            label_text = FIELDS_ES.get(key)
            value_label = QLabel(str(value) if value is not None else "—")
            value_label.setObjectName("detailValue")
            self.form_layout.addRow(f"{label_text}:", value_label)