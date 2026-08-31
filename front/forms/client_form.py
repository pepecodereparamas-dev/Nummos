from PySide6.QtWidgets import (
    QWidget, QFormLayout, QVBoxLayout,
    QLineEdit, QComboBox, QTextEdit, QPushButton, QMessageBox
)
from pydantic import ValidationError
from database.models import AutonomousCommunity
from validation.schemas_in import ClientIN
from validation.tools import clear_empty, validation_error_report
from front.assets.texts import FIELDS_ES
from src.router import Router, Message


class ClientForm(QWidget):

    def __init__(self):
        super().__init__()

        self.router = Router()

        self.root_layout = QVBoxLayout(self)
        self.root_layout.setContentsMargins(10, 10, 10, 10)
        self.root_layout.setSpacing(6)

        self.form_layout = QFormLayout()
        self.root_layout.addLayout(self.form_layout)

        # Inputs:
        self.name_input = QLineEdit()
        self.name_input.setMaxLength(255)
        self.name_input.setPlaceholderText("*")

        self.street_input = QLineEdit()
        self.street_input.setMaxLength(100)
        self.street_input.setPlaceholderText("*")

        self.number_input = QLineEdit()
        self.number_input.setMaxLength(25)
        self.number_input.setPlaceholderText("S/N")

        self.floor_input = QLineEdit()
        self.floor_input.setMaxLength(25)

        self.door_input = QLineEdit()
        self.door_input.setMaxLength(25)

        self.city_input = QLineEdit()
        self.city_input.setMaxLength(100)
        self.city_input.setPlaceholderText("*")

        self.postal_code_input = QLineEdit()
        self.postal_code_input.setMaxLength(5)
        self.postal_code_input.setPlaceholderText("*")

        self.community = QComboBox()
        for com in AutonomousCommunity:
            self.community.addItem(com.value, userData=com)

        self.phone_input = QLineEdit()
        self.phone_input.setMaxLength(9)
        self.phone_input.setPlaceholderText("*")

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("*")

        self.nif_input = QLineEdit()
        self.nif_input.setMaxLength(9)
        self.nif_input.setPlaceholderText("*")

        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Notas adicionales sobre el cliente (opcional)...")
        self.notes_input.setMaximumHeight(100)

        #Form layouts:
        self.form_layout.addRow("Nombre", self.name_input)
        self.form_layout.addRow("Calle", self.street_input)
        self.form_layout.addRow("Número", self.number_input)
        self.form_layout.addRow("Piso", self.floor_input)
        self.form_layout.addRow("Puerta", self.door_input)
        self.form_layout.addRow("Población", self.city_input)
        self.form_layout.addRow("C.P.", self.postal_code_input)
        self.form_layout.addRow("Comunidad/Ciudad Autónoma", self.community)
        self.form_layout.addRow("Teléfono", self.phone_input)
        self.form_layout.addRow("Email", self.email_input)
        self.form_layout.addRow("N.I.F", self.nif_input)
        self.form_layout.addRow("Notas", self.notes_input)

        self.save_button = QPushButton("Crear nuevo cliente.")
        self.root_layout.addWidget(self.save_button)

        self.save_button.clicked.connect(self._on_save_clicked)

    def _show_errors(self, report: dict):
        wrong_fields = [f"• {FIELDS_ES.get(error['loc'])}" for error in report]
        message = "Revisa los siguientes campos:\n\n" + "\n".join(wrong_fields)
        QMessageBox.warning(self, "Datos incorrectos", message)


    def _on_save_clicked(self):
        raw_data = {
            "name": self.name_input.text(),
            "street": self.street_input.text(),
            "number": self.number_input.text(),
            "floor": self.floor_input.text(),
            "door": self.door_input.text(),
            "city": self.city_input.text(),
            "postal_code": self.postal_code_input.text(),
            "community": self.community.currentText(),
            "phone_number": self.phone_input.text(),
            "email": self.email_input.text(),
            "nif": self.nif_input.text(),
            "notes": self.notes_input.toPlainText()
        }

        try:
            client = ClientIN(**clear_empty(raw_data))
            self.router.handle(Message(instruction="client_to_db", data=client.model_dump()))

        except ValidationError as ve:
            self._show_errors(validation_error_report(ve))