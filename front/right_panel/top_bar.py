from PySide6.QtWidgets import QWidget, QHBoxLayout, QPushButton
from PySide6.QtGui import QIcon


class TopBar(QWidget):
    def __init__(self):
        super().__init__()

        layout = QHBoxLayout(self)
        layout.setContentsMargins(2, 2, 2, 2)

        finder_btn = QPushButton()
        finder_btn.setObjectName("topBarBtn")
        finder_btn.setText("🔍 Buscar")
                
        daily_report_btn = QPushButton()
        daily_report_btn.setObjectName("topBarBtn")
        daily_report_btn.setText("Cierre del día")

        about_btn = QPushButton()
        about_btn.setObjectName("topBarBtn")
        about_btn.setText("Acerca de...")

        layout.addWidget(finder_btn)
        layout.addWidget(daily_report_btn)
        layout.addWidget(about_btn)
