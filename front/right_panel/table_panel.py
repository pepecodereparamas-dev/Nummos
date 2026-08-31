from PySide6.QtWidgets import (
    QWidget, QLabel, QVBoxLayout
    )
from PySide6.QtCore import Qt
from front.right_panel.data_table import DataTable
from front.right_panel.info_box import InfoBox


class TablePanel(QWidget):
    def __init__(self):
        super().__init__()

        self.root_layout = QVBoxLayout(self)
        self.root_layout.setSpacing(12)

        table_container = QWidget()
        table_container.setObjectName("tableContainer")
        table_layout = QVBoxLayout(table_container)
        table_layout.setContentsMargins(0, 0, 0, 0)
        table_layout.setSpacing(12)

        self.pending_invoices = DataTable(
            "Facturas pendientes de cobro",
            ["Cliente", "Importe"]
        )
        self.upcoming_jobs = DataTable(
            "Próximos trabajos",
            ["Cliente", "Fecha"]
        )

########################## EJEMPLOS, QUITAR Y VA DB #########################################
        self.pending_invoices.set_rows([
            ("Reparamas C.B.", self.fmt_euro(650)), 
            ("ExampleCustomer", self.fmt_euro(875.5) ), 
            ("Soluciones Fersisa", self.fmt_euro(123.75)), 
            ("GLS", self.fmt_euro(1570)),
            ("Los Caserinos", self.fmt_euro(540.75)),
            ("YaNoTengoMasEmpresas", self.fmt_euro(0.01))
            ])
        self.upcoming_jobs.set_rows([
            ("Reparamas C.B.", "12/08/2026"), 
            ("ExampleCustomer", "01/11/2026"), 
            ("Soluciones Fersisa", "11/11/2026"), 
            ("GLS", "09/01/2027")
            ])
########################## EJEMPLOS, QUITAR Y VA DB #########################################

        info_container = QWidget()
        info_container.setObjectName("infoContainer")
        info_layout = QVBoxLayout(info_container)
        info_layout.setContentsMargins(0, 0, 0, 0)
        info_layout.setSpacing(2)

        monthly_info = QLabel("En este mes...")
        monthly_info.setObjectName("title")
        monthly_info.setAlignment(Qt.AlignCenter)
        invoicing_box = InfoBox("Facturación", self.fmt_euro(11259))
        working_box = InfoBox("Trabajos\nRealizados", "45")

        info_layout.addWidget(monthly_info)
        info_layout.addWidget(invoicing_box)
        info_layout.addWidget(working_box)

        table_layout.addWidget(self.pending_invoices)
        table_layout.addWidget(self.upcoming_jobs)

        self.root_layout.addWidget(info_container, 28)
        self.root_layout.addWidget(table_container, 72)

    def fmt_euro(self, cantidad: float) -> str:
        return f"{cantidad:,.2f} €".replace(",", ".")
