from PySide6.QtWidgets import QWidget, QHBoxLayout


class RightPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.root_layout = QHBoxLayout(self)