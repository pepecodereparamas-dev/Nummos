from PySide6.QtWidgets import QWidget, QHBoxLayout, QPushButton
from front.pages.about_dialog import AboutDialog
from front.pages.search_dialog import SearchDialog
from front.pages.monthly_report_dialog import MonthlyReportDialog


class TopBar(QWidget):
    def __init__(self):
        super().__init__()

        layout = QHBoxLayout(self)
        layout.setContentsMargins(2, 2, 2, 2)

        finder_btn = QPushButton()
        finder_btn.setObjectName("topBarBtn")
        finder_btn.setText("🔍 Buscar")
        finder_btn.clicked.connect(self._on_search_clicked)
                
        monthly_report_btn = QPushButton()
        monthly_report_btn.setObjectName("topBarBtn")
        monthly_report_btn.setText("Resumen del mes")
        monthly_report_btn.clicked.connect(self._on_monthly_report_clicked)

        about_btn = QPushButton()
        about_btn.setObjectName("topBarBtn")
        about_btn.setText("Acerca de...")
        about_btn.clicked.connect(self._on_about_clicked)

        layout.addWidget(finder_btn)
        layout.addWidget(monthly_report_btn)
        layout.addWidget(about_btn)


    def _on_about_clicked(self):
        dialog = AboutDialog(self)
        dialog.exec()


    def _on_search_clicked(self):
        dialog = SearchDialog(self)
        dialog.exec()


    def _on_monthly_report_clicked(self):
        dialog = MonthlyReportDialog(self)
        dialog.exec()