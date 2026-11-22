from PySide6.QtWidgets import QPushButton, QMenu, QFileDialog
from PySide6.QtCore import QObject, QUrl
from PySide6.QtGui import QDesktopServices
from src.export_pdf.pdf_maker import PDFMaker
from src.errors import PDFError, EmailError
from src.router import Router, Message
from pathlib import Path


class PDFMenu(QMenu):
    def __init__(self, parent: QPushButton, client: dict, invoice: dict, maker_parent: QObject):
        super().__init__(parent)

        self._maker = PDFMaker()
        self._router = Router()
        self._client = client
        self._invoice = invoice
        self._maker_parent = maker_parent
        self._path: Path|None = None

        self.addAction("Guardar como PDF", self.on_save_pdf)
        self.addAction("Imprimir factura", self.print_pdf)
        self.addAction("Enviar por Email", self.send_email)
        self.addAction("Ver en formato PDF", self.pdf_view)


    def on_save_pdf(self) -> bool:
        invoice_number = self._invoice.get("invoice_number") or "sin_numero"

        destination, _ = QFileDialog.getSaveFileName(
            self._maker_parent,
            "Guardar factura como",
            f"{invoice_number}.pdf",
            "Archivos PDF (*.pdf)"
        )

        if not destination:
            return False

        try:
            path = self._maker.create_pdf_invoice(self._client, self._invoice, destination=destination)
            setattr(self, "_path", path)

        except PDFError as pe:
            self._router.handle(Message("error", str(pe)))

        return self._path is not None


    def print_pdf(self) -> bool:
        try:
            return self._maker.print_pdf_with_dialog(self._client, self._invoice, self._maker_parent)

        except PDFError as pe:
            self.router.handle(Message("error", str(pe)))

        return False


    def send_email(self) -> bool:
        if not self.on_save_pdf():
            return False

        email = self._client.get("email")
        invoice_number = self._invoice.get("invoice_number")

        if not email or not invoice_number:
            return False

        try:
            return self._maker.send_invoice_email(email, invoice_number, Path(self._path))

        except EmailError as ee:
            self.router.handle(Message("error", str(ee)))

        return False


    def pdf_view(self):
        if not self.on_save_pdf():
            return False
        
        QDesktopServices.openUrl(QUrl.fromLocalFile(self._path))
        return True

