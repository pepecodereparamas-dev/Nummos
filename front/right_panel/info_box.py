from PySide6.QtWidgets import (
    QWidget, QLabel, QHBoxLayout
    )
from PySide6.QtCore import Qt


class InfoBox(QWidget):
    def __init__(self, label: str,amount: str):
        super().__init__()

        self.root_layout = QHBoxLayout(self)
        self.root_layout.setContentsMargins(0, 0, 0, 0)
        self.root_layout.setSpacing(0)

        info_label = QLabel(label)
        info_label.setObjectName("infoLabel")
        info_label.setAlignment(Qt.AlignCenter)

        info_amount = QLabel(amount)
        info_amount.setObjectName("infoAmount")
        info_amount.setAlignment(Qt.AlignCenter)

        self.root_layout.addWidget(info_label)
        self.root_layout.addWidget(info_amount)