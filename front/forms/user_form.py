from PySide6.QtWidgets import (
    QWidget, QFormLayout, QVBoxLayout, QHBoxLayout,
    QLineEdit, QLabel, QPushButton, QMessageBox
)
from PySide6.QtCore import Signal
from pydantic import ValidationError

from validation.schemas_in import UserIN
from validation.tools import clear_empty, validation_error_report
from front.assets.texts import FIELDS_ES, PASSWORD_INSTRUCTIONS
from validation.tools import PwdHasher


class UserForm(QWidget):

    on_save = Signal(dict)

    def __init__(self):
        super().__init__()

        self.root_layout = QVBoxLayout(self)
        self.root_layout.setContentsMargins(10, 10, 10, 10)
        self.root_layout.setSpacing(6)

        self.form_layout = QFormLayout()
        self.root_layout.addLayout(self.form_layout, 60)

        #Inputs
        self.name_input = QLineEdit()
        self.name_input.setMaxLength(255)
        self.name_input.setPlaceholderText("*")

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("*")

        self.password_hint = QLabel(PASSWORD_INSTRUCTIONS)
        self.password_hint.setObjectName("hint")
        self.password_hint.setWordWrap(True)

        password_layout = QHBoxLayout()
        self.root_layout.setContentsMargins(2, 2, 2, 2)
        self.root_layout.setSpacing(2)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("*")

        self.password_btn = QPushButton("Generar")
        self.save_button = QPushButton("Crear nuevo usuario")


        #Form layouts:
        self.form_layout.addRow("Nombre", self.name_input)
        self.form_layout.addRow("Email", self.email_input)
        self.form_layout.addRow("Contraseña", self.password_input)

        password_layout.addWidget(self.password_hint, 60)
        password_layout.addWidget(self.password_btn, 40)

        self.root_layout.addLayout(password_layout, 20)
        self.root_layout.addWidget(self.save_button, 20)

        self.password_btn.clicked.connect(self.password_input.setText(PwdHasher(None).hashed_pwd))
        self.save_button.clicked.connect(self._on_save_clicked)

    def _show_errors(self, report: dict):
        wrong_fields = [f"• {FIELDS_ES.get(error['loc'])}" for error in report]
        message = "Revisa los siguientes campos:\n\n" + "\n".join(wrong_fields)
        QMessageBox.warning(self, "Datos incorrectos", message)
        

    def _on_save_clicked(self):
        
        raw_data = {
            "name": self.name_input.text(),
            "email": self.email_input.text(),
            "password": self.password_input.text(),
        }

        try:
            validated = UserIN(**raw_data)
            self.on_save.emit(self.prepared_user(validated))
            
        except ValidationError as ve:
            self._show_errors(validation_error_report(ve))


    def prepared_user(self, user_data: UserIN) -> dict:
        hasher = PwdHasher(user_data.password)

        user = user_data.model_dump()
        user["password"] = hasher.hashed_pwd
        print(user)

        return user
    


if __name__ == "__main__":
    import sys
    from PySide6.QtWidgets import QApplication

    app = QApplication(sys.argv)

    form = UserForm()
    form.setWindowTitle("Prueba ClientForm")
    form.resize(400, 500)
    form.show()

    sys.exit(app.exec())