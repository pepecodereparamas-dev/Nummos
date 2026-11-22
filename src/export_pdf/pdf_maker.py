from pathlib import Path
from src.export_pdf.invoice_pdf import build_invoice_pdf
from src.router import Router, Message
from database.models import MyCompany
from src.errors import PDFError
from PySide6.QtGui import QPageLayout, QPainter, QGuiApplication
from PySide6.QtPrintSupport import QPrinter, QPrintDialog
from PySide6.QtPdf import QPdfDocument
from src.settings_manager import SettingsManager
from urllib.parse import quote
import webbrowser


class PDFMaker():

    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)

        return cls._instance

    def __init__(self):

        if not hasattr(self, "inicializado"):
            self.inicializado = True

            self._dir: Path = SettingsManager().invoices_dir

            self._model = None
            self._item_data = None
            self._notes = "Gracias por confiar en nosotros. Cualquier duda sobre esta factura, no dude en contactarnos."

            self.router = Router()
            self.router.details.connect(self._get_my_company)
            self.router.handle(Message(instruction="my_company_check", model=MyCompany))


    def _get_my_company(self, data: dict, model: MyCompany):
        if data is not None and model == MyCompany:
            self._item_data = data


    def set_notes(self, new_notes: str):
        setattr(self, "_notes", new_notes)


    def _prepare_pdf_data(self, client: dict, invoice: dict):
        self.router.handle(Message(instruction="my_company_check", model=MyCompany))

        return {
            "company": self._item_data,
            "client": client,
            **invoice,
            "notes": self._notes
        }
    

    def create_pdf_invoice(self, client: dict, invoice: dict, destination: str | None = None) -> str | None:
        invoice_number = invoice.get("invoice_number") or "sin_numero"

        prepared_data = self._prepare_pdf_data(client, invoice)

        if prepared_data.get("company") is None:
            raise PDFError(ValueError(
                "No hay datos de empresa guardados. Ve a 'Mi Empresa' y rellena el formulario antes de generar facturas."
            ))

        if destination:
            pdf_route = Path(destination)
            pdf_route.parent.mkdir(parents=True, exist_ok=True)

        else:
            if not self._dir.is_dir():
                raise PDFError(FileNotFoundError(f"La carpeta de destino no existe: {self._dir}"))
            pdf_route = self._dir / f"{invoice_number}.pdf"

        try:
            return build_invoice_pdf(prepared_data, str(pdf_route))

        except Exception as e:
            raise PDFError(e)
        

    def print_pdf_with_dialog(self, client: dict, invoice: dict, parent=None) -> bool:
        pdf_path = self.create_pdf_invoice(client, invoice)

        document = QPdfDocument()
        if document.load(pdf_path) != QPdfDocument.Error.None_:
            raise PDFError(RuntimeError("No se pudo abrir el PDF generado para imprimir."))

        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        printer.setPageOrientation(QPageLayout.Orientation.Portrait)

        dialog = QPrintDialog(printer, parent)
        dialog.setWindowTitle("Imprimir factura")

        if dialog.exec() != QPrintDialog.DialogCode.Accepted:
            return False

        painter = QPainter()
        if not painter.begin(printer):
            raise PDFError(RuntimeError("No se pudo iniciar la impresión."))

        page_count = document.pageCount()
        target_size = printer.pageRect(QPrinter.Unit.DevicePixel).size().toSize()

        for page_index in range(page_count):
            image = document.render(page_index, target_size)
            painter.drawImage(0, 0, image)
            if page_index < page_count - 1:
                printer.newPage()

        painter.end()
        return True


    def send_invoice_email(self, email: str, invoice_number: str, path: Path):

        company_name = (self._item_data or {}).get("name", "")

        topic = f"Factura {invoice_number}"
        body = (
            "Estimado/a cliente,\n\n"
            "Adjunto a este correo encontrará el archivo PDF con los detalles de su factura.\n\n"
            "Un cordial saludo,\n"
            f"{company_name}"
        )

        topic_encoded = quote(topic)
        body_encoded = quote(body)

        mailto_url = f"mailto:{email}?subject={topic_encoded}&body={body_encoded}"

        clipboard = QGuiApplication.clipboard()
        clipboard.setText(str(path.resolve()))

        webbrowser.open(mailto_url)