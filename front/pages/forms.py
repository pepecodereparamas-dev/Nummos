from PySide6.QtWidgets import (
    QWidget, QFormLayout, QVBoxLayout, QHBoxLayout, 
    QComboBox, QSizePolicy, QTextEdit, QLineEdit, 
    QLabel, QPushButton, QMessageBox, QDoubleSpinBox,
    QFileDialog, QDateEdit, QCalendarWidget
)
from PySide6.QtCore import QLocale, QDate, Qt
from pydantic import ValidationError
from database.models import AutonomousCommunity
from validation.tools import clear_data, validation_error_report
from src.auth.security import random_pwd, hash_pwd, is_valid_password
from front.assets.texts import FIELDS_ES, PASSWORD_HINT
from database.models import Client, Product, User, MyCompany, Job
from validation.schemas_in import ClientIN, ProductIN, UserIN, MyCompanyIN, JobIN
from front.pages.small import ClientSmallPage, RelationSelector
from src.router import Router, Message


class BaseForm(QWidget):

    schema = None
    model = None
    instruction = "create"

    def __init__(self):
        super().__init__()

        self.router = Router()

        self.form_container = QWidget()
        self.form_container.setObjectName("formCard")

        self.container_layout = QVBoxLayout(self.form_container)
        self.container_layout.setContentsMargins(16, 16, 16, 16)
        self.container_layout.setSpacing(4)

        self.root_layout = QVBoxLayout(self)
        self.bottom_layout = QHBoxLayout()
        self.root_layout.setContentsMargins(10, 10, 10, 10)
        self.root_layout.setSpacing(6)

        self.form_layout = QFormLayout()

        self.container_layout.addLayout(self.form_layout)
        self.root_layout.addWidget(self.form_container)

        self.save_button = QPushButton("Crear")
        self.save_button.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        self.bottom_layout.addStretch()
        self.bottom_layout.addWidget(self.save_button)
        self.root_layout.addLayout(self.bottom_layout)

        self.save_button.clicked.connect(self._on_save_clicked)


    def _add_rows(self, labels: list, fields: list):
        if not labels or not fields:
            raise NotImplementedError

        for label, field in zip(labels, fields):
            self.form_layout.addRow(label, getattr(self, field))
        

    def _on_save_clicked(self):
        raw_data = self._get_raw_data()

        try:
            data = self.schema(**clear_data(raw_data))
            self.router.handle(Message(instruction=self.instruction, data=data.model_dump(), model=self.model))

        except ValidationError as ve:
            self._show_errors(validation_error_report(ve))


    def _get_raw_data(self):
        raise NotImplementedError


    def _show_errors(self, report: dict):
        wrong_fields = [
            f"• {FIELDS_ES.get(error['loc'])}" for error in report
            ]
        message = "Revisa los siguientes campos:\n\n" + "\n".join(wrong_fields)

        QMessageBox.warning(self, "Datos incorrectos", message)

    

#---------------------------------------------------------------------------------------------------------------------#
                                            ### COMPANY ### 
#---------------------------------------------------------------------------------------------------------------------#

class CompanyForm(BaseForm):

    def __init__(self):
        super().__init__()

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

#---------------------------------------------------------------------------------------------------------------------#
                                            ### CLIENT ### 
#---------------------------------------------------------------------------------------------------------------------#

class ClientForm(CompanyForm):

    schema = ClientIN
    model = Client

    def __init__(self):
        super().__init__()

        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Notas adicionales sobre el cliente (opcional)...")
        self.notes_input.setMaximumHeight(100)

        #Form layouts:
        labels = (
            "Nombre", "Calle", "Número", "Piso", "Puerta", 
            "Población", "C.P.", "Comunidad/Ciudad Autónoma", 
            "Teléfono", "Email", "N.I.F", "Notas"
            )
        fields = (
            "name_input", "street_input", "number_input", "floor_input",
            "door_input", "city_input", "postal_code_input", "community", 
            "phone_input", "email_input", "nif_input", "notes_input"
        )
        self._add_rows(labels, fields)


    def _get_raw_data(self):
        return  {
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

#---------------------------------------------------------------------------------------------------------------------#
                                            ### PRODUCT ### 
#---------------------------------------------------------------------------------------------------------------------#

class ProductForm(BaseForm):

    schema = ProductIN
    model = Product

    def __init__(self):
        super().__init__()

        self._create()
        self._build_form()

    def _create(self):
        self.name_input = QLineEdit()
        self.name_input.setMaxLength(255)
        self.name_input.setPlaceholderText("*")

        self.price_input = QDoubleSpinBox()
        self.price_input.setDecimals(2)
        self.price_input.setMinimum(0.01)
        self.price_input.setMaximum(999999999.99)
        self.price_input.setSuffix(" €")
        self.price_input.setLocale(QLocale(QLocale.English, QLocale.UnitedStates))
        self.price_input.setMaximumWidth(120)

        self.description_input = QTextEdit()
        self.description_input.setPlaceholderText("Descripción del producto (opcional)...")
        self.description_input.setMaximumHeight(100)


    def _build_form(self):
        name_price_layout = QHBoxLayout()
        name_price_layout.setSpacing(12)

        name_form = QFormLayout()
        name_form.addRow("Nombre", self.name_input)

        price_form = QFormLayout()
        price_form.addRow("Precio", self.price_input)

        name_price_layout.addStretch()
        name_price_layout.addLayout(name_form, stretch=2)
        name_price_layout.addLayout(price_form, stretch=1)
        name_price_layout.addStretch()

        self.form_layout.addRow(name_price_layout)
        self.form_layout.addRow("Descripción", self.description_input)

        self.root_layout.insertStretch(0)
        self.root_layout.insertStretch(self.root_layout.indexOf(self.bottom_layout))


    def _get_raw_data(self):
        return {
            "name": self.name_input.text(),
            "price": self.price_input.value(),
            "description": self.description_input.toPlainText()
        }

#---------------------------------------------------------------------------------------------------------------------#
                                            ### USER ### 
#---------------------------------------------------------------------------------------------------------------------#

class UserForm(BaseForm):

    schema = UserIN
    model = User

    def __init__(self):
        super().__init__()
        self.first_stage = True

        self.password = None
        self.status = True
        self.form_layout.setSpacing(10)

        self._create()
        self._config()
        self._create_password_section()
        self._build_form()
        self._connect()


    def _create(self):
        self.name_input = QLineEdit()
        self.name_input.setMaxLength(255)
        self.name_input.setPlaceholderText("*")

        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("*")

        self.password_input = QLineEdit()
        self.password_input.setMaxLength(255)
        self.password_input.setPlaceholderText("*")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setObjectName("passwordInput")

        self.password_label = QLabel("Contraseña")
        self.password_label.setObjectName("passwordLabel")

        self.second_password_input = QLineEdit()
        self.second_password_input.setMaxLength(255)
        self.second_password_input.setPlaceholderText("*")
        self.second_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.second_password_input.setObjectName("passwordInput")

        self.second_password_label = QLabel("Confirmar")
        self.second_password_label.setObjectName("passwordLabel")

        self.generate_password_btn = QPushButton("Generar contraseña segura")

        self.save_password_btn = QPushButton("Aceptar")
        self.save_password_btn.setObjectName("savePasswordBtn")

        self.confirm_password_btn = QPushButton("Confirmar")
        self.confirm_password_btn.setObjectName("savePasswordBtn")

        self.password_hint = QLabel(PASSWORD_HINT)
        self.password_hint.setWordWrap(True)
        self.password_hint.setContentsMargins(10, 10, 10, 10)


    def _config(self):
        first_stage_widgets = (
            "password_input", "save_password_btn", "generate_password_btn"
            )

        second_stage_widgets = (
            "second_password_label", "second_password_input", "confirm_password_btn"
        )

        self.password = None if self.first_stage else self.password_input.text()

        if self.first_stage:
            self.password_input.clear()
            self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
            self.second_password_input.clear()

        for first_stage_widget, second_stage_widget in zip(first_stage_widgets, second_stage_widgets):
            
            w_1: QWidget = getattr(self, first_stage_widget)
            w_2: QWidget = getattr(self, second_stage_widget)

            w_1.setEnabled(self.first_stage)
            w_1.style().unpolish(w_1)
            w_1.style().polish(w_1)

            w_2.setVisible(not self.first_stage)
            w_2.style().unpolish(w_2)
            w_2.style().polish(w_2)


    def _create_password_section(self):
        self.first_password_layout = QHBoxLayout()
        self.first_password_layout.addWidget(self.password_label)
        self.first_password_layout.addWidget(self.password_input)
        self.first_password_layout.addWidget(self.save_password_btn)

        self.second_password_layout = QHBoxLayout()
        self.second_password_layout.addWidget(self.second_password_label)
        self.second_password_layout.addWidget(self.second_password_input)
        self.second_password_layout.addWidget(self.confirm_password_btn)

        self.password_lines_layout = QVBoxLayout()
        self.password_lines_layout.addLayout(self.first_password_layout)
        self.password_lines_layout.addLayout(self.second_password_layout)

        self.generate_password_layout = QHBoxLayout()
        self.generate_password_layout.addStretch()
        self.generate_password_layout.addWidget(self.generate_password_btn)
        self.generate_password_layout.addStretch()

   
    def _build_form(self):
        labels = ["Nombre", "Email"]
        fields = ["name_input", "email_input"]

        self._add_rows(labels, fields)
        self.form_layout.addRow(self.password_hint)
        self.form_layout.addRow(self.generate_password_layout)
        self.form_layout.addRow(self.password_lines_layout)


    def _connect(self):
        self.generate_password_btn.clicked.connect(self._on_generate_password_clicked)
        self.save_password_btn.clicked.connect(self._on_save_password)
        self.confirm_password_btn.clicked.connect(self._check_passwords)

   
    def _get_raw_data(self):
        return {
            "name": self.name_input.text(),
            "email": self.email_input.text(),
            "hashed_password": hash_pwd(self.password) if self.password else "",
            "status": self.status
        }


    def _on_generate_password_clicked(self):
        password = random_pwd()
        self.password_input.setEchoMode(QLineEdit.EchoMode.Normal)
        self.password_input.setText(password)
        self.password_input.setEnabled(False)


    def _on_save_password(self):
        posible_password = self.password_input.text()

        if not is_valid_password(posible_password):
            QMessageBox.warning(self, "Error", "La contraseña no cumple con los requisitos de seguridad.")
            self.password_input.clear()

        else:
            self.first_stage = False
            self._config()


    def _confirm_stage(self):
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_password_btn.setEnabled(False)
        self.second_password_input.setEnabled(False)
        self.second_password_label.setEnabled(False)


    def _check_passwords(self):
        passwords_match = self.second_password_input.text() == self.password

        if not passwords_match:
            QMessageBox.warning(self, "Error", "Las contraseñas no coinciden")
            self.first_stage = True
            self._config()

        else:
            self._confirm_stage()
            QMessageBox.information(self, "Éxito", "Contraseña creada.")


#---------------------------------------------------------------------------------------------------------------------#
                                            ### FIRST USER FORM ### 
#---------------------------------------------------------------------------------------------------------------------#

class FirstUserForm(UserForm):
    def __init__(self):
        super().__init__()
        self.save_button.clicked.connect()

    def _register_user(self):
        raw_data = self._get_raw_data()

        try:
            data = self.schema(**clear_data(raw_data))
            self.router.handle(Message("register_user", data.model_dump(), self.model))

        except ValidationError as ve:
            self._show_errors(validation_error_report(ve))

#---------------------------------------------------------------------------------------------------------------------#
                                            ### MY COMPANY ### 
#---------------------------------------------------------------------------------------------------------------------#

class MyCompanyForm(CompanyForm):

    schema = MyCompanyIN
    model = MyCompany

    def __init__(self):
        super().__init__()

        self.logo_input = QLineEdit()
        self.logo_input.setReadOnly(True)
        self.logo_input.setPlaceholderText("Ninguna imagen seleccionada")

        self.select_logo_btn = QPushButton("Examinar...")
        self.select_logo_btn.clicked.connect(self._on_select_logo_clicked)

        self.iban_input = QLineEdit()
        self.iban_input.setPlaceholderText("Opcional")

        self.logo_layout = QHBoxLayout()
        self.logo_layout.addWidget(self.logo_input)
        self.logo_layout.addWidget(self.select_logo_btn)

        # Form layout:
        labels = (
            "Nombre", "Calle", "Número", "Piso", "Puerta",
            "Población", "C.P.", "Comunidad/Ciudad Autónoma",
            "Teléfono", "Email", "N.I.F", "IBAN", "Logo"
        )
        fields = (
            "name_input", "street_input", "number_input", "floor_input",
            "door_input", "city_input", "postal_code_input", "community",
            "phone_input", "email_input", "nif_input", "iban_input", "logo_layout"
        )
        self._add_rows(labels, fields)


    def _on_select_logo_clicked(self):
        file_path, _ = QFileDialog.getOpenFileName(
            self, "Seleccionar logo", "", "Imágenes (*.png *.jpg *.jpeg *.bmp)"
        )

        if file_path:
            self.logo_input.setText(file_path)


    def _get_raw_data(self):
        return {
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
            "logo_dir": self.logo_input.text(),
            "iban": self.iban_input.text()
        }

#---------------------------------------------------------------------------------------------------------------------#
                                            ### JOB ### 
#---------------------------------------------------------------------------------------------------------------------#

class JobForm(BaseForm):

    schema = JobIN
    model = Job
    _edit_budget = False

    def __init__(self):
        super().__init__()

        self._create()
        self._build_form()


    def _create(self):

        self.client_selector = RelationSelector(ClientSmallPage)
        self.client_selector.setEnabled(True)

        button_height = self.client_selector.select_button.sizeHint().height()
        self.client_selector.select_button.setFixedHeight(button_height)

        self.client_label = QLabel("Cliente")
        self.client_label.setFixedHeight(button_height)

        self.date_input = QDateEdit()
        self.date_input.setCalendarPopup(True)
        self.date_input.setDate(QDate.currentDate())
        self.date_input.setDisplayFormat("dd/MM/yyyy")
        self.date_input.setMinimumDate(QDate.currentDate())

        calendar = self.date_input.calendarWidget()
        calendar.setFixedSize(300, 300)
        calendar.setMinimumSize(300, 300)
        calendar.setLocale(QLocale(QLocale.Spanish, QLocale.Spain))
        calendar.setFirstDayOfWeek(Qt.Monday)
        calendar.setGridVisible(True)
        calendar.setVerticalHeaderFormat(QCalendarWidget.NoVerticalHeader)

        self.budget_input = QDoubleSpinBox()
        self.budget_input.setDecimals(2)
        self.budget_input.setMinimum(0.00)
        self.budget_input.setMaximum(999999999.99)
        self.budget_input.setSuffix(" €")
        self.budget_input.setLocale(QLocale(QLocale.English, QLocale.UnitedStates))
        self.budget_input.setMaximumWidth(120)

        self.notes_input = QTextEdit()
        self.notes_input.setPlaceholderText("Notas adicionales sobre el trabajo (opcional)...")
        self.notes_input.setMaximumHeight(100)


    def _build_form(self):
        date_budget_row = QHBoxLayout()
        date_budget_row.setContentsMargins(0, 0, 0, 0)
        date_budget_row.setSpacing(12)

        date_group = QHBoxLayout()
        date_group.addWidget(QLabel("Fecha"))
        date_group.addWidget(self.date_input)

        budget_group = QHBoxLayout()
        budget_group.addWidget(QLabel("Presupuesto"))
        budget_group.addWidget(self.budget_input)

        date_budget_row.addLayout(date_group)
        date_budget_row.addStretch()
        date_budget_row.addLayout(budget_group)

        client_row = QHBoxLayout()
        client_row.setContentsMargins(0, 0, 0, 0)
        client_row.setSpacing(8)
        client_row.addWidget(self.client_label)
        client_row.addWidget(self.client_selector.line_edit, stretch=1)
        client_row.addWidget(self.client_selector.select_button)

        self.form_layout.addRow(date_budget_row)
        self.form_layout.addRow(client_row)
        self.form_layout.addRow("Notas", self.notes_input)

        self.root_layout.insertStretch(0)
        self.root_layout.insertStretch(self.root_layout.indexOf(self.bottom_layout))


    def _get_raw_data(self):
        budget = self.budget_input.value()
        return {
            "client_id": self.client_selector.selected_id(),
            "date": self.date_input.date().toPython(),
            "budget": budget if budget != 0.00 else None,
            "notes": self.notes_input.toPlainText(),
            "done": False
        }

#---------------------------------------------------------------------------------------------------------------------#
                                            ### INVOICE ITEM ### 
#---------------------------------------------------------------------------------------------------------------------#
#---------------------------------------------------------------------------------------------------------------------#
                                            ### INVOICE ### 
#---------------------------------------------------------------------------------------------------------------------#