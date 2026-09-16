from PySide6.QtWidgets import (
    QWidget, QLabel, QHBoxLayout
    )
from PySide6.QtCore import Qt


class InfoBox(QWidget):
    def __init__(self, label: str):
        super().__init__()

        self.value = None

        self.root_layout = QHBoxLayout(self)
        self.root_layout.setContentsMargins(0, 0, 0, 0)
        self.root_layout.setSpacing(0)

        self.info_label = QLabel(label)
        self.info_label.setObjectName("infoLabel")
        self.info_label.setAlignment(Qt.AlignCenter)

        self.info_data = QLabel()
        self.info_data.setObjectName("infoAmount")
        self.info_data.setAlignment(Qt.AlignCenter)

        self.root_layout.addWidget(self.info_label)
        self.root_layout.addWidget(self.info_data)


    def set_data(self, data: str):
        self.info_data.setText(data if data else "")

