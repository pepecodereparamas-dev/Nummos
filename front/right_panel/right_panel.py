from PySide6.QtWidgets import QWidget, QHBoxLayout, QVBoxLayout

from front.right_panel.main_panel import MainPanel
from front.right_panel.table_panel import TablePanel
from front.right_panel.top_bar import TopBar



class RightPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.root_layout = QHBoxLayout(self)

        self.center_panel = QWidget()
        center_layout = QVBoxLayout(self.center_panel)
        center_layout.setContentsMargins(2, 2, 2, 2)

        self.top_bar = TopBar()
        self.main_panel = MainPanel()

        center_layout.addWidget(self.top_bar, 10)
        center_layout.addWidget(self.main_panel, 90)

        self.table_panel = TablePanel()

        self.root_layout.addWidget(self.center_panel, 72)
        self.root_layout.addWidget(self.table_panel, 28)


    def open_page(self, key: str):
        self.main_panel.open_page(key)