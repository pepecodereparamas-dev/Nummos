
import sys
from validation.schemas_in import ProductIN
from front.ui.pastel_theme import build_stylesheet
from validation.tools import validation_error_report, clear_empty

from PySide6.QtWidgets import (
    QApplication, QDialog, QVBoxLayout, QFormLayout, QLineEdit,
    QDialogButtonBox, QLabel, QMessageBox
)
from PySide6.QtCore import Qt
from pydantic import ValidationError


class ProductDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Nuevo producto")
        self.resize(380, 260)
        self.result_data: ProductIN | None = None  # acá queda el producto validado
        self._build_ui()

    def _build_ui(self):
        root = QVBoxLayout(self)
        root.setContentsMargins(25, 20, 25, 20)
        root.setSpacing(12)

        title = QLabel("Nuevo producto")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        root.addWidget(title)
        root.addSpacing(20)

        form = QFormLayout()
        form.setVerticalSpacing(10)

        self.name = QLineEdit()
        self.price = QLineEdit()
        self.price.setPlaceholderText("0.00")
        self.description = QLineEdit()

        form.addRow("Nombre", self.name)
        form.addRow("Precio", self.price)
        form.addRow("Descripción (opcional)", self.description)
        root.addLayout(form)

        root.addStretch()

        # Botonera estándar de diálogo: Save/Cancel ya vienen con la lógica de accept/reject
        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.button(QDialogButtonBox.Save).setText("Guardar")
        buttons.button(QDialogButtonBox.Cancel).setText("Cancelar")
        buttons.button(QDialogButtonBox.Cancel).setObjectName("warning")
        buttons.accepted.connect(self._on_save)
        buttons.rejected.connect(self.reject)
        root.addWidget(buttons)

    def _on_save(self):
        data = {
            "name": self.name.text().strip(),
            "price": self.price.text().strip().replace(",", "."),
            "description": self.description.text().strip() or None,
        }

        for k, v in data.items(): 
            print(type(k), type(v))

        clean_data = clear_empty(data)

        for k, v in clean_data.items(): 
            print(type(k), type(v))

        try:
            product = ProductIN(**clean_data)
            self.result_data = product
            self.accept()  # cierra el diálogo devolviendo QDialog.Accepted

        except ValidationError as ve:
            report = validation_error_report(ve)
            fields = [v for error in report['errors'] for k, v in error.items() if k == "input"]
            text = f"Campos con errores: {report['number']}" + "\n".join(*fields)
            QMessageBox.warning(self, "Error en las entradas", text)

        



app = QApplication(sys.argv)
app.setStyleSheet(build_stylesheet())

dialog = ProductDialog()
if dialog.exec() == QDialog.Accepted:
    print("Producto guardado:", dialog.result_data.model_dump())
else:
    print("Cancelado, no se guardó nada.")

sys.exit(0)