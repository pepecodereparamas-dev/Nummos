import enum
import json
from PySide6.QtCore import QDate, Qt, QSize
from PySide6.QtGui import QFont, QIcon
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, 
    QFormLayout, QLineEdit, QComboBox, 
    QPushButton, QMessageBox, QLabel, 
    QTextEdit, QSizePolicy,
    QToolButton, QCheckBox
)
from front.small_widgets import Calendar, Pricer, BooleanButton
from front.main_widgets import InvoiceItemsField, PercentAmountField
from front.assets.texts import FIELDS_ES, SQLITE_MODEL, PYDANTIC_SCHEMA, DANGER_CONFIRM_DIALOG
from src.router import Router, Message
from validation.schemas_out import (
    ClientOUT, ProductOUT, 
    UserOUT, MyCompanyOUT, 
    JobOUT, OperationOUT,
    InvoiceOUT
    )
from database.models import (
    Client, Product, User, MyCompany, Job, 
    Operation, Invoice, InvoiceStatus, PaymentMethod
    )
from front.pages.small import RelationSelector, ClientSmallPage, DangerConfirmDialog
from validation.tools import fmt_euro
from src.export_pdf.pdf_menu import PDFMenu
from src.errors import PDFError
from front.assets.paths import resource_path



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
        self.setObjectName("formCard")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.adjustSize()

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

        self._build_content()


    def _build_content(self):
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

        self.delete_button = QToolButton()
        self.delete_button.setObjectName("rowDeleteBtn")
        self.delete_button.setIcon(QIcon(resource_path("front/assets/icons/trash_icon.png")))
        self.delete_button.setIconSize(QSize(18, 18))
        self.delete_button.setToolTip("Borrar")
        self.delete_button.clicked.connect(self._on_delete)


    def _build_relation_row(self, field: str, selector: RelationSelector) -> QHBoxLayout:
        row_layout = QHBoxLayout()
        row_layout.setContentsMargins(0, 0, 0, 0)
        row_layout.setSpacing(8)
        row_layout.addStretch()
        row_layout.addWidget(QLabel(FIELDS_ES.get(field, field)))
        row_layout.addWidget(selector)
        row_layout.addStretch()

        return row_layout


    def _set_ables(self):
        if self.editable:
            self.actions_layout.addWidget(self.edit_button)
 
        self.actions_layout.addWidget(self.cancel_button)
        self._build_extra_actions()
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
            return RelationSelector(small_page_cls, initial_item=self._original_data[field] if isinstance(value, dict) else None)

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


    def _build_date_field(self, value):
        if not value:
            placeholder = QLineEdit("Sin vencimiento")
            placeholder.setReadOnly(True)
            return placeholder

        date_edit = Calendar()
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
        if self._confirm(self.confirm_delete_text, "Confirmar borrado"):
            self.router.handle(Message(instruction=self.delete_instruction, data=self.item_id, model=self.model))


    def _confirm(self, message: str, title: str = "Confirmar acción") -> bool:
        box = QMessageBox(self)
        box.setIcon(QMessageBox.Icon.Question)
        box.setWindowTitle(title)
        box.setText(message)

        si_btn = box.addButton("Sí", QMessageBox.ButtonRole.YesRole)
        no_btn = box.addButton("No", QMessageBox.ButtonRole.NoRole)
        box.setDefaultButton(no_btn)

        box.exec()
        return box.clickedButton() == si_btn


    def _build_extra_actions(self):
        pass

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
    deletable = False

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

#---------------------------------------------------------------------------------------------------------------------#
                                            ### INVOICE ### 
#---------------------------------------------------------------------------------------------------------------------#

class InvoiceDetailPage(BaseDetailPage):
    model = Invoice
    schema = InvoiceOUT

    def __init__(self, item_data):
        self._invoice_status = item_data.get("status")
        self.editable = self._it_can_be()
        self.deletable = self._it_can_be()
        self._subtotal = item_data.get("subtotal", 0) or 0
        super().__init__(item_data)

 
    def _it_can_be(self):
        return self._invoice_status == InvoiceStatus.ALBARAN.value


    def _build_content(self):
        self._build_widgets()
        self._build_action_bar()
        self._build_header_section()
        self._build_items_section()
        self._build_totals_section()
        self.root_layout.addStretch()


    def _build_widgets(self):
        self.edit_button = QPushButton("Editar")
        self.edit_button.setObjectName("topBarBtn")
        self.edit_button.setFixedWidth(100)
        self.edit_button.clicked.connect(self._on_edit_or_save)

        self.cancel_button = QPushButton("Cancelar")
        self.cancel_button.setObjectName("topBarBtn")
        self.cancel_button.clicked.connect(self._on_cancel)

        self.delete_button = QPushButton("Borrar")
        self.delete_button.setObjectName("warning")
        self.delete_button.clicked.connect(self._on_delete)


    def _build_action_bar(self):
        self.actions_layout = QHBoxLayout()

        if self.editable:
            self.actions_layout.addWidget(self.edit_button)

        self.status_widget = self._get_widget_by_status()

        self.status_container = QWidget()
        self.status_container.setObjectName("spacer")
        status_container_layout = QHBoxLayout(self.status_container)
        status_container_layout.setContentsMargins(0, 0, 0, 0)

        if self.status_widget is not None:
            status_container_layout.addWidget(self.status_widget)
        status_container_layout.addWidget(self.cancel_button)
        self.cancel_button.setVisible(False)

        self.actions_layout.addWidget(self.status_container)
        self.actions_layout.addStretch()

        if self.deletable:
            self.actions_layout.addWidget(self.delete_button)

        self.root_layout.addLayout(self.actions_layout)


    def _get_invoice_status(self):
        status_type = self.item_data.get("status")
        return "Albarán" if status_type == InvoiceStatus.ALBARAN.value else f"Factura {status_type}"


    def _build_header_section(self):
        header_layout = QHBoxLayout()

        left_column = QVBoxLayout()
        left_column.setAlignment(Qt.AlignmentFlag.AlignLeft)

        status = self._get_invoice_status()
        top_row = QHBoxLayout()
        top_row.addWidget(QLabel(f"{self.item_data.get("invoice_number")} {status}" or "Sin número"))

        self.client_selector = RelationSelector(
            ClientSmallPage, initial_item=self.item_data.get("client")
        )
        self.client_selector.setEnabled(False)

        client_row = QHBoxLayout()
        client_row.setContentsMargins(0, 0, 0, 0)
        client_row.setSpacing(8)
        client_row.addWidget(self.client_selector, stretch=1)

        left_column.addLayout(top_row)
        left_column.addLayout(client_row)

        right_column = QVBoxLayout()
        right_column.setAlignment(Qt.AlignmentFlag.AlignRight)

        self.date_display = Calendar()
        self._set_calendar_date(self.date_display, self.item_data.get("date"))
        self.date_display.setEnabled(False)
        right_column.addWidget(self.date_display)

        self._build_due_date_reserved_area(right_column)

        header_layout.addLayout(left_column)
        header_layout.addStretch()
        header_layout.addLayout(right_column)

        self.root_layout.addLayout(header_layout)


    def _build_due_date_reserved_area(self, parent_layout):
        self.due_date_container = QWidget()
        self.due_date_container.setObjectName("spacer")
        due_date_layout = QVBoxLayout(self.due_date_container)
        due_date_layout.setContentsMargins(0, 0, 0, 0)

        self.due_date_checkbox = QCheckBox("Vencimiento")
        self.due_date_input = Calendar()

        due_date_layout.addWidget(self.due_date_checkbox)
        due_date_layout.addWidget(self.due_date_input)

        has_due_date = self.item_data.get("due_date") is not None
        self.due_date_checkbox.setChecked(has_due_date)

        if has_due_date:
            self._set_calendar_date(self.due_date_input, self.item_data["due_date"])

        self.due_date_checkbox.toggled.connect(self.due_date_input.setEnabled)

        self._toggle_due_date_editor(self._editing)

        self.due_date_container.setFixedHeight(self.due_date_container.sizeHint().height())

        parent_layout.addWidget(self.due_date_container)


    def _toggle_due_date_editor(self, editing: bool):
        has_due_date = self.item_data.get("due_date") is not None

        if has_due_date:
            self.due_date_checkbox.setEnabled(editing)
            self.due_date_input.setEnabled(editing and self.due_date_checkbox.isChecked())

        else:
            self.due_date_checkbox.setVisible(editing)
            self.due_date_input.setVisible(self.due_date_checkbox.isChecked() and editing)



    def _build_items_section(self):
        self._item_details = InvoiceItemsField(self.item_data.get("items"), editable=self.editable)
        self._item_details._add_items()
        self._item_details.totals_changed.connect(self._on_totals_changed)
        self._item_details.set_editing(False)
        self.root_layout.addWidget(self._item_details)


    def _build_totals_section(self):
        subtotal = self._subtotal
        discount_amount = self.item_data.get("discount", 0) or 0
        iva_amount = self.item_data.get("iva", 0) or 0
        total_amount = self.item_data.get("total", 0) or 0

        discount_percent = round((discount_amount / subtotal) * 100) if subtotal else 0
        base_iva = subtotal - discount_amount
        iva_percent = round((iva_amount / base_iva) * 100) if base_iva else 21

        self._discount = discount_amount
        self._iva = iva_amount
        self._total = total_amount

        self.discount_field = PercentAmountField("Descuento", initial_percent=discount_percent, initial_base=subtotal)
        self.discount_field.setEnabled(False)
        self.discount_field.spin_box.valueChanged.connect(lambda _: self._on_totals_changed(self._subtotal))

        self.iva_field = PercentAmountField("I.V.A", initial_percent=iva_percent, initial_base=base_iva)
        self.iva_field.setEnabled(False)

        self.total_label = QLabel(f"Total: {fmt_euro(total_amount)}")

        totals_layout = QVBoxLayout()
        totals_layout.setAlignment(Qt.AlignmentFlag.AlignRight)
        totals_layout.addWidget(self.discount_field, alignment=Qt.AlignmentFlag.AlignRight)
        totals_layout.addWidget(self.iva_field, alignment=Qt.AlignmentFlag.AlignRight)
        totals_layout.addWidget(self.total_label, alignment=Qt.AlignmentFlag.AlignRight)

        self._build_payment_method()

        bottom_layout = QHBoxLayout()
        bottom_layout.addLayout(self.payment_print)
        bottom_layout.addLayout(totals_layout)

        self.root_layout.addLayout(bottom_layout)


    def _build_payment_method(self):
        payment_label = QLabel("Método de pago")
        
        self.payment_method = QComboBox()
        self.payment_method.setObjectName("popupUpCombo")
        for method in PaymentMethod:
            self.payment_method.addItem(method.value, method)

        self.payment_method.setEnabled(self._editing)
        self.payment_method.setCurrentText(self.item_data.get("payment_method"))

        self.payment_layout = QHBoxLayout()
        self.payment_layout.addWidget(payment_label, alignment=Qt.AlignmentFlag.AlignLeft)
        self.payment_layout.addWidget(self.payment_method)

        self._to_pdf_btn = self._to_pdf()

        self.payment_print = QVBoxLayout()
        self.payment_print.addWidget(self._to_pdf_btn)
        self.payment_print.addLayout(self.payment_layout)


    def _get_widget_by_status(self) -> QWidget | None:
        match self._invoice_status:
            case InvoiceStatus.ALBARAN.value:
                btn = QPushButton("Facturar")
                btn.clicked.connect(lambda: self._apply_status(InvoiceStatus.PENDIENTE))
                return btn

            case InvoiceStatus.PENDIENTE.value:
                boolean_btn = BooleanButton("Pagada", "Impagada")
                boolean_btn.first_button.clicked.connect(lambda: self._apply_status(InvoiceStatus.PAGADA))
                boolean_btn.second_button.clicked.connect(lambda: self._apply_status(InvoiceStatus.IMPAGADA))
                return boolean_btn

            case InvoiceStatus.IMPAGADA.value:
                btn = QPushButton("Pagada")
                btn.setObjectName("booleanBtn1")
                btn.clicked.connect(lambda: self._apply_status(InvoiceStatus.PAGADA))
                return btn

            case InvoiceStatus.PAGADA.value:
                label = QLabel()
                label.setObjectName("okLabel")
                label.setToolTip("Factura ya pagada.")
                label.setPixmap(
                    QIcon(resource_path("front/assets/icons/check_icon.png")).pixmap(QSize(20, 20))
                )
                label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                return label

            case _:
                return None


    def _apply_status(self, new_status: InvoiceStatus):
        msg = f"¿Confirmas el cambio del estado de la factura a {new_status.value}?"
        if new_status == InvoiceStatus.PAGADA:
            msg += "\nEsta acción no se puede deshacer."

        if not self._confirm(msg):
            return

        updated_data = {"id": self.item_id, "status": new_status.name}
        self.router.handle(Message(instruction=self.update_instruction, data=updated_data, model=self.model))

        self._invoice_status = new_status.value
        self._original_data["status"] = new_status.value
        self.item_data["status"] = new_status.value


    def _set_editing(self, editing: bool):
        if editing:
            self._payment_method_snapshot = self.payment_method.currentText()

        self._editing = editing
        self.edit_button.setText("Guardar" if editing else "Editar")
        if self.status_widget is not None:
            self.status_widget.setVisible(not editing)

        self.cancel_button.setVisible(editing)        
        self.delete_button.setDisabled(editing)

        self.discount_field.setEnabled(editing)
        self._item_details.set_editing(editing)
        self._toggle_due_date_editor(editing)
        self.payment_method.setEnabled(editing)
        self.client_selector.setEnabled(editing)


    def _on_cancel(self):
        original = self._original_data

        has_due_date = bool(original.get("due_date"))
        self.due_date_checkbox.setChecked(has_due_date)
        if has_due_date:
            self._set_calendar_date(self.due_date_input, original["due_date"])

        self._item_details.reset_items(original.get("items", []))
        self.payment_method.setCurrentText(self._payment_method_snapshot)

        subtotal = original.get("subtotal", 0) or 0
        discount_amount = original.get("discount", 0) or 0
        discount_percent = round((discount_amount / subtotal) * 100) if subtotal else 0
        self.discount_field.spin_box.setValue(discount_percent)

        self._set_editing(False)


    def _collect_updated_data(self) -> dict:
        return {
            "id": self.item_id,
            "due_date": (
                self.due_date_input.date().toPython()
                if self.due_date_checkbox.isChecked() else None
            ),
            "items": self._item_details.get_items(),
            "discount": self.discount_field.amount(),
            "iva": self._iva,
            "payment_method": self.payment_method.currentData().name,
            "subtotal": self._subtotal,
            "total": self._total,
        }


    def _on_totals_changed(self, subtotal: float):
        self._subtotal = subtotal
        self.discount_field.set_base(subtotal)
        self._discount = self.discount_field.amount()

        base = subtotal - self._discount
        self.iva_field.set_base(base)
        self._iva = self.iva_field.amount()

        self._total = round(base + self._iva, 2)
        self.total_label.setText(f"Total: {fmt_euro(self._total)}")


    def _build_pdf_payload(self) -> dict:
        return {
            "invoice_number": self.item_data.get("invoice_number"),
            "date": self.item_data.get("date"),
            "status": self._invoice_status,
            "due_date": (
                self.due_date_input.date().toPython()
                if self.due_date_checkbox.isChecked() else None
            ),
            "payment_method": self.payment_method.currentData().value,
            "items": self._item_details.get_items_for_display(),
            "discount": self._discount,
            "iva": self._iva,
            "iva_percent": self.iva_field.value(),
            "subtotal": self._subtotal,
            "total": self._total,
        }

        
    def _to_pdf(self):
        pdf_btn = QPushButton("Imprimir PDF")
        pdf_btn.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        pdf_btn.adjustSize()

        client = self.item_data.get("client")
        pdf_data = self._build_pdf_payload()
        pdf_menu = PDFMenu(pdf_btn, client, pdf_data, self)

        pdf_btn.setMenu(pdf_menu)

        return pdf_btn


    @staticmethod
    def _set_calendar_date(calendar: Calendar, value):
        if value:
            day = value.split("T")[0] if isinstance(value, str) else value
            qdate = QDate.fromString(str(day), "yyyy-MM-dd")

            if qdate.isValid():
                calendar.setDate(qdate)