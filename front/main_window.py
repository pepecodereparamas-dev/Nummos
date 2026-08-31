
import sys
from PySide6.QtWidgets import (
    QApplication, QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QFrame, QMainWindow
)
from PySide6.QtCore import Qt

from front.main_menu.sidebar import Sidebar
from front.right_panel.right_panel import RightPanel
from front.ui.stylesheet import build_stylesheet
from front.ui.pastel_theme import ROLES
from src.info_manager import InfoManager

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("IsAFact")
        self.resize(1200, 800)
        self.setMinimumSize(900, 600)

        central = QWidget()
        self.setCentralWidget(central)

        self.root = QHBoxLayout(central)
        self.create_widgets()
        

    def create_widgets(self):
        self.sidebar = Sidebar()
        self.right_panel = RightPanel()

        self.root.addWidget(self.sidebar, 28)
        self.root.addWidget(self.right_panel, 72)




app = QApplication(sys.argv)
app.setStyleSheet(build_stylesheet(ROLES))
main_window = MainWindow()
main_window.show()

sys.exit(app.exec())