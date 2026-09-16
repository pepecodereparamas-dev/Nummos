import enum
import json
from PySide6.QtCore import QDate
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, 
    QFormLayout, QLineEdit, QComboBox, 
    QPushButton, QMessageBox, QLabel, 
    QTextEdit, QDialog
)
from front.small_widgets import Calendar, Pricer
from front.assets.texts import FIELDS_ES, SQLITE_MODEL, PYDANTIC_SCHEMA
from src.router import Router, Message
from validation.schemas_out import (
    ClientOUT, ProductOUT, 
    UserOUT, MyCompanyOUT, 
    JobOUT, OperationOUT
    )
from database.models import (
    Client, Product, User, MyCompany, Job, Operation
    )
from front.pages.small import RelationSelector, ClientSmallPage, DangerConfirmDialog


class BaseDetailPage(QWidget):

    model: SQLITE_MODEL = None
    schema: PYDANTIC_SCHEMA = None
    editable = True
    deletable = True
    update_instruction = "update"
    delete_instruction = "delete"
    confirm_delete_text = "¿Seguro que quieres eliminar este elemento? Esta acción no se puede deshacer."
    EXCLUDED_FIELDS = {"id"}
    DATE_FIELDS: set[str] = set()
    RELATION_FIELDS: dict[str, tuple] = {}  #{field("client", "product"): SmallPage, field_id}
    NUMERIC_FIELDS: set[str] = set()
    GROUPED_ROWS: list[tuple[str, ...]] = [] 
    TEXT_FIELDS: set[str] = set()


    def __init__(self, item_data: dict):
        super().__init__()
        self.setObjectName("tableContainer")
        self.router = Router()
        self.close_key_prefix = f"{self.model.__name__}::details"

        self.item_data = item_data
        self.item_id = item_data.get("id")
        self._original_data = dict(item_data)
        self._editing = False
        self._inputs: dict[str, QLineEdit | QComboBox | RelationSelector] = {}

        self.fields = [
            field for field in self.schema.model_fields if field not in self.EXCLUDED_FIELDS
        ]

        self.root_layout = QVBoxLayout(self)
        self.root_layout.setContentsMargins(16, 16, 16, 16)
        self.root_layout.setSpacing(12)

        self.actions_layout = QHBoxLayout()
        self.form_layout = QFormLayout()

        self._build_widgets()
        self._set_ables()
        self._build_fields()

        self.root_layout.addLayout(self.actions_layout)
        self.root_layout.addLayout(self.form_layout)
        self.root_layout.addStretch()


    def _build_widgets(self):
        self.edit_button = QPushButton("Editar")
        self.edit_button.setObjectName("topBarBtn")
        self.edit_button.clicked.connect(self._on_edit_or_save)

        self.cancel_button = QPushButton("Cancelar")
        self.cancel_button.setObjectName("topBarBtn")
        
        self.cancel_button.clicked.connect(self._on_cancel)
        self.cancel_button.setVisible(False)

        self.delete_button = QPushButton("Borrar")
        self.delete_button.setObjectName("warning")
        self.delete_button.clicked.connect(self._on_delete)


    def _build_relation_row(self, field: str, selector: RelationSelector) -> QHBoxLayout:
        button_height = selector.select_button.sizeHint().height()
        selector.select_button.setFixedHeight(button_height)

        label_and_input = QHBoxLayout()
        label_and_input.setContentsMargins(0, 0, 0, 0)
        label_and_input.setSpacing(8)
        label_and_input.addWidget(QLabel(FIELDS_ES.get(field, field)))
        label_and_input.addWidget(selector.line_edit, stretch=1)

        row_layout = QHBoxLayout()
        row_layout.setContentsMargins(0, 0, 0, 0)
        row_layout.setSpacing(8)
        row_layout.addLayout(label_and_input, stretch=1)
        row_layout.addWidget(selector.select_button)
        row_layout.addStretch()

        return row_layout


    def _set_ables(self):
        if self.editable:
            self.actions_layout.addWidget(self.edit_button)

        self.actions_layout.addWidget(self.cancel_button)
        self.actions_layout.addStretch()

        if self.deletable:
            self.actions_layout.addWidget(self.delete_button)


    def _build_fields(self):
        for field in self.fields:
            self._inputs[field] = self._create_input_for_field(field)

        already_placed = set()

        for group in self.GROUPED_ROWS:
            row_layout = QHBoxLayout()
            row_layout.setContentsMargins(0, 0, 0, 0)
            row_layout.setSpacing(12)

            for i, field in enumerate(group):
                if i > 0:
                    row_layout.addStretch()

                label = QLabel(FIELDS_ES.get(field, field))
                row_layout.addWidget(label)
                row_layout.addWidget(self._inputs[field])
                already_placed.add(field)

            self.form_layout.addRow(row_layout)

        for field in self.fields:

            if field in already_placed:
                continue

            input_field = self._inputs[field]

            if isinstance(input_field, RelationSelector):
                self.form_layout.addRow(self._build_relation_row(field, input_field))

            else:
                label = FIELDS_ES.get(field, field)
                self.form_layout.addRow(label, input_field)


    def _create_input_for_field(self, field: str) -> QComboBox|QLineEdit|Calendar|Pricer|RelationSelector|QTextEdit:
        enum_type = self._get_enum_type(field)
        value = self.item_data.get(field, "")

        if enum_type is not None:
            return self._build_enum_field(enum_type, value)

        return self._build_widget_for_value(field, value)


    def _build_enum_field(self, enum_type: type[enum.Enum], value) -> QComboBox:
        input_field = QComboBox()

        for member in enum_type:
            input_field.addItem(member.value, userData=member)

        input_field.setCurrentText(str(value))
        input_field.setMouseTracking(True)
        input_field.setEnabled(False)
        return input_field


    def _build_widget_for_value(self, field: str, value):
        if field in self.DATE_FIELDS:
            return self._build_date_field(value)

        elif field in self.NUMERIC_FIELDS:
            return self._build_numeric_field(value)

        elif field in self.RELATION_FIELDS:
            small_page_cls, _ = self.RELATION_FIELDS[field]
            return RelationSelector(small_page_cls, initial_item=value if isinstance(value, dict) else None)

        elif field in self.TEXT_FIELDS:
            return self._build_box_text(value)

        else:
            return self._build_plain_field(value)


    def _build_box_text(self, value):
        if isinstance(value, dict):
            value = json.dumps(value, indent=4, ensure_ascii=False)

        input_field = QTextEdit()
        input_field.setPlainText(value)
        input_field.setEnabled(self._editing)

        font = QFont("Consolas", 10)
        font.setStyleHint(QFont.Monospace)
        input_field.setFont(font)

        input_field.setLineWrapMode(QTextEdit.WidgetWidth)

        return input_field


    def _build_plain_field(self, value) -> QLineEdit:
        match value:
            case bool():
                value = self._unbool(value)
                input_field = QLineEdit(value)

            case dict():
                input_field = QLineEdit(str(value.get('name', '')))

            case _:
                input_field = QLineEdit(str(value or ""))

        input_field.setReadOnly(True)
        return input_field


    def _get_enum_type(self, field: str) -> type[enum.Enum] | None:
        annotation = self.schema.model_fields[field].annotation

        if isinstance(annotation, type) and issubclass(annotation, enum.Enum):
            return annotation

        return None


    def _unbool(self, field: bool) -> str:
        if self.schema is UserOUT:
            return "Activo" if field else "Inactivo"

        elif self.schema is JobOUT:
            return "Completado" if field else "Pendiente"


    def _build_date_field(self, value) -> Calendar:
        date_edit = Calendar()

        if value:
            day = value.split("T")[0] if isinstance(value, str) else value
            qdate = QDate.fromString(day, "yyyy-MM-dd")

            if qdate.isValid():
                date_edit.setDate(qdate)

        date_edit.setEnabled(False)
        return date_edit


    def _set_editing(self, editing: bool):
        self._editing = editing

        for input_field in self._inputs.values():

            if isinstance(input_field, (QComboBox, Calendar, RelationSelector, Pricer, QTextEdit)):
                input_field.setEnabled(editing)

            else:
                input_field.setReadOnly(not editing)

        self.edit_button.setText("Guardar" if editing else "Editar")
        self.cancel_button.setVisible(editing)
        self.delete_button.setDisabled(editing)


    def _collect_updated_data(self) -> dict:
        updated_data = {"id": self.item_id}

        for field, input_field in self._inputs.items():
            match input_field:
                case QComboBox():
                    updated_data[field] = input_field.currentData().name

                case Calendar():
                    updated_data[field] = input_field.date().toPython()

                case Pricer():
                    updated_data[field] = input_field.value()

                case RelationSelector():
                    _, id_field = self.RELATION_FIELDS[field]
                    updated_data[id_field] = input_field.selected_id()

                case QTextEdit():
                    updated_data[field] = input_field.toPlainText()

                case _:
                    updated_data[field] = input_field.text().strip()

        return updated_data


    def _build_numeric_field(self, value) -> Pricer:
        spin_box = Pricer()
        spin_box.setEnabled(self._editing)
        spin_box.setValue(
            value if isinstance(value, float) else 0.00
            )

        return spin_box

    
    def _on_edit_or_save(self):
        if self._editing:
            updated_data = self._collect_updated_data()
            self.router.handle(Message(instruction=self.update_instruction, data=updated_data, model=self.model))
            self._original_data.update(updated_data)
            self._set_editing(False)

        else:
            self._set_editing(True)


    def _on_cancel(self):
        for field, input_field in self._inputs.items():
            original_value = self._original_data.get(field, "")

            if isinstance(input_field, QComboBox):
                input_field.setCurrentText(str(original_value))

            elif isinstance(input_field, Calendar):
                day = original_value.split("T")[0] if isinstance(original_value, str) else original_value
                qdate = QDate.fromString(day, "yyyy-MM-dd")
                if qdate.isValid():
                    input_field.setDate(qdate)

            elif isinstance(input_field, Pricer):
                input_field.setValue(float(original_value) if original_value not in (None, "") else 0.0)

            elif isinstance(input_field, RelationSelector):
                input_field.reset(original_value if isinstance(original_value, dict) else None)

            else:
                input_field.setText(str(original_value or ""))

        self._set_editing(False)

    def _on_delete(self):
        answer = QMessageBox(self)
        answer.setIcon(QMessageBox.Icon.Question)
        answer.setWindowTitle("Confirmar borrado")
        answer.setText(self.confirm_delete_text)

        si_btn = answer.addButton("Sí", QMessageBox.ButtonRole.YesRole)
        no_btn = answer.addButton("No", QMessageBox.ButtonRole.NoRole)
        answer.setDefaultButton(no_btn)

        answer.exec()
        clicked_button = answer.clickedButton()

        if clicked_button == si_btn:
            self.router.handle(Message(instruction=self.delete_instruction, data=self.item_id, model=self.model))

#---------------------------------------------------------------------------------------------------------------------#
                                            ### CLIENT ### 
#---------------------------------------------------------------------------------------------------------------------#


class ClientDetailPage(BaseDetailPage):
    model = Client
    schema = ClientOUT
    TEXT_FIELDS = {"notes"}

#---------------------------------------------------------------------------------------------------------------------#
                                            ### PRODUCT ### 
#---------------------------------------------------------------------------------------------------------------------#

class ProductDetailPage(BaseDetailPage):
    model = Product
    schema = ProductOUT
    NUMERIC_FIELDS = {"price"}
    TEXT_FIELDS = {"description"}

    def _collect_updated_data(self) -> dict:
        updated_data = super()._collect_updated_data()
        updated_data["price"] = updated_data["price"]

        return updated_data

#---------------------------------------------------------------------------------------------------------------------#
                                            ### USER ### 
#---------------------------------------------------------------------------------------------------------------------#

class UserDetailPage(BaseDetailPage):
    model = User
    schema = UserOUT
    editable = False
    deletable = False

#---------------------------------------------------------------------------------------------------------------------#
                                            ### MY USER ### 
#---------------------------------------------------------------------------------------------------------------------#

class MyUserDetailPage(BaseDetailPage):
    model = User
    schema = UserOUT
    editable = True
    deletable = True


    def _on_delete(self):
        dialog = DangerConfirmDialog(self)
        
        if dialog.exec() == QDialog.Accepted:
            print("eliminado mi usuario")
            '''self.router.handle(
                Message(
                    instruction=self.delete_instruction, 
                    data=self.item_id, 
                    model=self.model
                )
            )'''

#---------------------------------------------------------------------------------------------------------------------#
                                            ### MY COMPANY ### 
#---------------------------------------------------------------------------------------------------------------------#

class MyCompanyDetailPage(BaseDetailPage):
    model = MyCompany
    schema = MyCompanyOUT
    deletable = False

#---------------------------------------------------------------------------------------------------------------------#
                                            ### JOB ### 
#---------------------------------------------------------------------------------------------------------------------#

class JobDetailPage(BaseDetailPage):
    model = Job 
    schema = JobOUT
    EXCLUDED_FIELDS = {"id", "done"}
    DATE_FIELDS = {"date"}
    RELATION_FIELDS = {"client": (ClientSmallPage, "client_id")}
    NUMERIC_FIELDS = {"budget"}
    GROUPED_ROWS = [("date", "budget")]
    TEXT_FIELDS = {"notes"}

#---------------------------------------------------------------------------------------------------------------------#
                                            ### OPERATIONS ### 
#---------------------------------------------------------------------------------------------------------------------#

class OperationDetailPage(BaseDetailPage):
    model = Operation
    schema = OperationOUT
    deletable = False
    editable = False
    EXCLUDED_FIELDS = {"id" ,"date", "user_id"}
    TEXT_FIELDS = {"description"}
