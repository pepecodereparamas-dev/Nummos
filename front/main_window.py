from src.router import Router, Message
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QMainWindow
)
from front.main_menu.sidebar import Sidebar
from front.right_panel.right_panel import RightPanel


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Nummos")
        self.resize(1200, 800)
        self.setMinimumSize(900, 600)

        self.central = QWidget()
        self.setCentralWidget(self.central)

        self.root = QHBoxLayout(self.central)
        self.create_widgets()

        Router().handle(Message(instruction="refresh"))


    def create_widgets(self):
        self.sidebar = Sidebar()
        self.right_panel = RightPanel()

        self.root.addWidget(self.sidebar, 28)
        self.root.addWidget(self.right_panel, 72)

