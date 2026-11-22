from datetime import date
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QTableWidget, QTableWidgetItem, QHeaderView, QFrame,
    QFileDialog, QMessageBox
)
from PySide6.QtCore import Qt
from database.models import Invoice, Job
from src.router import Router, Message
from src.errors import PDFError
from src.export_pdf.monthly_report_pdf import build_monthly_report_pdf
from src.settings_manager import SettingsManager
from validation.tools import fmt_euro
from front.ui.theme_manager import ThemeManager
from front.ui.themes import THEMES

_MESES = [
    "enero", "febrero", "marzo", "abril", "mayo", "junio",
    "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"
]


def _periodo_label(d: date) -> str:
    return f"{_MESES[d.month - 1].capitalize()} de {d.year}"


def _same_month(iso_datetime: str | None, year: int, month: int) -> bool:
    if not iso_datetime:
        return False

    fecha = iso_datetime.split("T")[0]  # "2026-09-29"
    partes = fecha.split("-")

    if len(partes) < 2:
        return False

    return int(partes[0]) == year and int(partes[1]) == month


class MonthlyReportDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Cierre del mes")
        self.setMinimumSize(600, 540)

        self.router = Router()
        self._today = date.today()
        self._year = self._today.year
        self._month = self._today.month
        self._pending_models = {Invoice, Job}
        self._my_company: dict|None = None

        self._month_invoices: list[dict] = []
        self._jobs_count = 0
        self._jobs_done_count = 0
        self._totals_by_status: dict[str, dict] = {}
        self._grand_total = 0.0

        roles = THEMES[ThemeManager().current]

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(18, 18, 18, 16)
        root_layout.setSpacing(10)

        title_label = QLabel("Cierre del mes")
        title_label.setStyleSheet(f"font-size:20px; font-weight:700; color:{roles['text']};")

        subtitle_label = QLabel(_periodo_label(self._today))
        subtitle_label.setStyleSheet(f"font-size:12px; color:{roles['text_muted']};")

        root_layout.addWidget(title_label)
        root_layout.addWidget(subtitle_label)

        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setStyleSheet(f"color:{roles['border']};")
        root_layout.addWidget(divider)

        self.invoices_summary_label = QLabel("Cargando...")
        self.invoices_summary_label.setWordWrap(True)
        self.invoices_summary_label.setStyleSheet(f"font-size:13px; color:{roles['text']};")
        root_layout.addWidget(self.invoices_summary_label)

        self.invoices_table = QTableWidget(0, 4)
        self.invoices_table.setObjectName("compactTable")
        self.invoices_table.setHorizontalHeaderLabels(["Nº", "Cliente", "Estado", "Total"])
        self.invoices_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeToContents)
        self.invoices_table.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)
        self.invoices_table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.invoices_table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.invoices_table.verticalHeader().setVisible(False)
        self.invoices_table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.invoices_table.setSelectionMode(QTableWidget.NoSelection)
        root_layout.addWidget(self.invoices_table, 1)

        self.jobs_summary_label = QLabel("Cargando...")
        self.jobs_summary_label.setWordWrap(True)
        self.jobs_summary_label.setStyleSheet(f"font-size:13px; color:{roles['text']};")
        root_layout.addWidget(self.jobs_summary_label)

        pdf_button = QPushButton("Generar PDF")
        pdf_button.clicked.connect(self._on_generate_pdf)

        close_button = QPushButton("Cerrar")
        close_button.setFixedWidth(100)
        close_button.clicked.connect(self.accept)

        button_row = QHBoxLayout()
        button_row.addWidget(pdf_button)
        button_row.addStretch()
        button_row.addWidget(close_button)
        root_layout.addLayout(button_row)

        self.router.items_loaded.connect(self._on_items_loaded)
        self.router.handle(Message(instruction="load", model=Invoice))
        self.router.handle(Message(instruction="load", model=Job))
        self.router.handle(Message(instruction="my_company_check"))


    def _on_items_loaded(self, items: list, model):
        if model not in self._pending_models:
            return

        self._pending_models.discard(model)

        if model is Invoice:
            self._process_invoices(items)
        elif model is Job:
            self._process_jobs(items)

    def _process_invoices(self, items: list[dict]):
        month_items = [
            inv for inv in items
            if _same_month(inv.get("date"), self._year, self._month)
        ]

        self._month_invoices = month_items
        self._grand_total = sum(inv.get("total", 0) for inv in month_items)

        by_status: dict[str, dict] = {}
        for inv in month_items:
            status = inv.get("status", "")
            entry = by_status.setdefault(status, {"count": 0, "total": 0.0})
            entry["count"] += 1
            entry["total"] += inv.get("total", 0)

        self._totals_by_status = by_status

        if month_items:
            desglose = " · ".join(f"{v['count']} {k}" for k, v in by_status.items())
            self.invoices_summary_label.setText(
                f"<b>{len(month_items)}</b> factura(s)/albarán(es) este mes, "
                f"por un total de <b>{fmt_euro(self._grand_total)}</b>.<br>"
                f"<span style='font-size:11px;'>{desglose}</span>"
            )
        else:
            self.invoices_summary_label.setText("No hay facturas ni albaranes registrados este mes.")

        self.invoices_table.setRowCount(0)

        for inv in month_items:
            row = self.invoices_table.rowCount()
            self.invoices_table.insertRow(row)

            number = inv.get("invoice_number") or "(sin nº)"
            client_name = (inv.get("client") or {}).get("name", "")
            status = inv.get("status", "")
            total_str = fmt_euro(inv.get("total", 0))

            self.invoices_table.setItem(row, 0, QTableWidgetItem(number))
            self.invoices_table.setItem(row, 1, QTableWidgetItem(client_name))
            self.invoices_table.setItem(row, 2, QTableWidgetItem(status))
            self.invoices_table.setItem(row, 3, QTableWidgetItem(total_str))

    def _process_jobs(self, items: list[dict]):
        month_items = [
            job for job in items
            if _same_month(job.get("date"), self._year, self._month)
        ]

        self._jobs_count = len(month_items)
        self._jobs_done_count = sum(1 for job in month_items if job.get("done"))

        if month_items:
            self.jobs_summary_label.setText(
                f"<b>{self._jobs_count}</b> trabajo(s) registrado(s) este mes "
                f"({self._jobs_done_count} completado(s))."
            )
        else:
            self.jobs_summary_label.setText("No se ha registrado ningún trabajo este mes.")

    def _on_generate_pdf(self):
        if self._pending_models:
            QMessageBox.information(self, "Espera", "Todavía se están cargando los datos, inténtalo en un momento.")

        else:
            default_name = f"cierre_{self._year}_{self._month:02d}.pdf"
            default_dir = SettingsManager().invoices_dir

            destination, _ = QFileDialog.getSaveFileName(
                self, "Guardar cierre mensual como",
                f"{default_dir}/{default_name}", "Archivos PDF (*.pdf)"
            )

            if destination:
                data = {
                    "company_name": "",
                    "period_label": _periodo_label(self._today),
                    "invoices": [
                        {
                            "number": inv.get("invoice_number") or "(sin nº)",
                            "date": (inv.get("date") or "").split("T")[0],
                            "client": (inv.get("client") or {}).get("name", ""),
                            "status": inv.get("status", ""),
                            "total": inv.get("total", 0),
                        }
                        for inv in self._month_invoices
                    ],
                    "jobs_count": self._jobs_count,
                    "jobs_done_count": self._jobs_done_count,
                    "totals_by_status": self._totals_by_status,
                    "grand_total": self._grand_total,
                }

                try:
                    build_monthly_report_pdf(data, destination)
                    QMessageBox.information(self, "Éxito", "El cierre mensual se ha guardado correctamente.")

                except Exception as e:
                    self.router.handle(Message("error", str(PDFError(e))))