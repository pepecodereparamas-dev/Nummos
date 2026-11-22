from PySide6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout, 
    QPushButton, QHBoxLayout, QMessageBox
    )
from PySide6.QtCore import Qt, Slot, QSize
from PySide6.QtGui import QIcon
from datetime import datetime
from front.right_panel.data_table import DataTable
from front.right_panel.info_box import InfoBox
from validation.tools import fmt_euro
from src.router import Router, Message
from src.auth.log_session import Session
from database.models import Job, Invoice, InvoiceStatus
from front.assets.paths import resource_path



class TablePanel(QWidget):
    def __init__(self):
        super().__init__()

        self._create()
        self._connect()
        self._build()
        

    def _create(self):
        self.router = Router()
        self.session = Session()

        self.root_layout = QVBoxLayout(self)
        self.root_layout.setSpacing(12)

        self.table_container = QWidget()
        self.table_container.setObjectName("tableContainer")

        self.user_widget = QWidget()
        self.user_widget.setObjectName("userContainer")

        self.user_label = QLabel()
        self.user_label.setObjectName("loggedUser")

        self.logout_btn = QPushButton()
        self.logout_btn.setIcon(QIcon(resource_path("front/assets/icons/logout_icon.png")))
        self.logout_btn.setIconSize(QSize(20, 20))
        self.logout_btn.setLayoutDirection(Qt.RightToLeft)
        self.logout_btn.setObjectName("logout")
        self.logout_btn.adjustSize()
        self.logout_btn.setToolTip("Cerrar sesión")

        self.user_layout = QHBoxLayout(self.user_widget)
        self.user_layout.setContentsMargins(4, 4, 4, 4)
        self.user_layout.setSpacing(8)
        self.user_layout.addStretch()

        self.table_layout = QVBoxLayout(self.table_container)
        self.table_layout.setContentsMargins(0, 0, 0, 0)
        self.table_layout.setSpacing(12)

        self.info_container = QWidget()
        self.info_container.setObjectName("infoContainer")

        self.info_layout = QVBoxLayout(self.info_container)
        self.info_layout.setContentsMargins(0, 0, 0, 0)
        self.info_layout.setSpacing(2)

        self.pending_invoices = DataTable(
            "Facturas pendientes de cobro",
            ["Cliente", "Importe"]
        )
        self.upcoming_jobs = DataTable(
            "Próximos trabajos",
            ["Cliente", "Fecha"]
        )

        self.profit_box = InfoBox("Ingresos")
        self.jobs_box = InfoBox("Trabajos\nRealizados")

        self.monthly_info = QLabel("En este mes...")
        self.monthly_info.setObjectName("title")
        self.monthly_info.setAlignment(Qt.AlignCenter)


    def _connect(self):
        self.router.refresh.connect(self.refresh_info)
        self.router.items_loaded.connect(self._chosse_info_box)
        self.logout_btn.clicked.connect(self._on_close_session)


    def _build(self):
        self.user_layout.addStretch()

        items = {
            "info_layout": (
                "user_label", "monthly_info", "profit_box", "jobs_box"
            ),
            "table_layout": (
                "pending_invoices", "upcoming_jobs"
            ),
            "user_layout": (
                "user_label", "logout_btn"
            )

        }

        for layout, widgets in items.items():
            self._add_widgets(layout, widgets)

        self.user_layout.addStretch()

        self.root_layout.addWidget(self.user_widget, 11)
        self.root_layout.addWidget(self.info_container, 24)
        self.root_layout.addWidget(self.table_container, 65)


    def _add_widgets(self, layout: str, widgets: tuple[str]):
        layout: QVBoxLayout|QHBoxLayout = getattr(self, layout)

        for widget in widgets:
            layout.addWidget(getattr(self, widget))


    def refresh_info(self):
        self.router.handle(Message(instruction="load", model=Job))
        self.router.handle(Message(instruction="load", model=Invoice))
        self.user_label.setText(self._user_name())


    @Slot(list, object)
    def _chosse_info_box(self, data: list[dict], model: object):
        match model.__name__:
            case "Job":
                true_list, false_list = self._sep_by_field_value(data, "done", True)

                self.jobs_box.set_data(str(self._get_monthly_done_jobs(true_list)))
                self._get_upcoming_jobs(false_list)

            case "Invoice":
                true_list, false_list = self._sep_by_field_value(data, "status", InvoiceStatus.PAGADA.value)

                self._get_monthly_profit(true_list)
                self._get_pendings_invoices(false_list)


    def _sep_by_field_value(self, data: list[dict], field: str, true_value: object):
        true_list, false_list = [], []

        for item in data:
            if item.get(field) == true_value:
                true_list.append(item)
            else:
                false_list.append(item)

        return true_list, false_list


    def _is_this_month(self, iso_date: str | None) -> bool:
        if not iso_date:
            return False

        try:
            value = datetime.fromisoformat(iso_date)
        except ValueError:
            return False

        now = datetime.now()
        return value.year == now.year and value.month == now.month


    def _get_monthly_profit(self, invoices: list[dict]):
        total_amount = [
            invoice.get("total")
            for invoice in invoices
            if self._is_this_month(invoice.get("date"))
        ]

        self.profit_box.set_data(fmt_euro(sum(total_amount)))


    def _get_monthly_done_jobs(self, done_jobs: list[dict]) -> int:
        return len([
            job for job in done_jobs
            if self._is_this_month(job.get("date"))
        ])


    def _get_pendings_invoices(self, pending_invoices: list[dict]):
        clients = []
        amounts = []
        invoices = [
            i for i in pending_invoices if i.get("status") not in (InvoiceStatus.PAGADA.value, InvoiceStatus.ALBARAN.value)
        ]

        for i in invoices:
            clients.append(i.get("client"))
            amounts.append(i.get("total"))

        self.pending_invoices.set_rows(
            [
                (client.get("name"), fmt_euro(amount)) for client, amount in zip(clients, amounts)
            ]
        )


    def _get_upcoming_jobs(self, upcoming_jobs: list[dict]):
        clients_list: list[dict] = [
            job.get("client") for job in upcoming_jobs
        ]
        dates_list: list[str] = [
            job.get("date") for job in upcoming_jobs
        ]

        names = (
            client.get("name", "Desconocido") for client in clients_list if client is not None
            )
        dates = (
            date.split('T')[0] for date in dates_list if date is not None
        )

        self.upcoming_jobs.set_rows(sorted(
            [
                (name, date) for name, date in zip(names, dates)
            ], 
            key=lambda row: datetime.fromisoformat(row[1])
            ))

    def _user_name(self):
        if self.session.is_logged_in():
            user = self.session.get_user()
            if user:
                user_name: str = user.get("name", "Usuario")
                sep_name: list[str] = user_name.split()

            return ' '.join(sep_name[:2]) or sep_name[0]
      

    def _on_close_session(self):
        confirm_request: bool = self._confirm_close_session_request()

        if confirm_request:
            self.session.logout()


    def _confirm_close_session_request(self) -> bool:
        msg_box = QMessageBox(self)
        msg_box.setIcon(QMessageBox.Warning)
        msg_box.setWindowTitle("Atención")
        msg_box.setText("¿Seguro que deseas cerrar la sesión?")

        si_btn = msg_box.addButton("Sí", QMessageBox.YesRole)
        no_btn = msg_box.addButton("No", QMessageBox.NoRole)
        msg_box.setDefaultButton(no_btn)

        msg_box.exec_()

        return msg_box.clickedButton() == si_btn