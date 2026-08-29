from PySide6.QtWidgets import QWidget, QLabel, QHBoxLayout 
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt

class ContactBox(QWidget):
    def __init__(self, icon_dir: str, text: str):
        super().__init__()

        self.content_layout = QHBoxLayout(self)
        self.content_layout.setContentsMargins(10, 5, 5, 10)

        icon_label = QLabel()
        icon_label.setObjectName("icon")
        icon_label.setPixmap(QPixmap(icon_dir).scaled(24, 24, Qt.KeepAspectRatio, Qt.SmoothTransformation))
        icon_label.setFixedSize(24, 24)
        
        text_label = QLabel(text)
        text_label.setObjectName("sidebarLink")

        self.content_layout.addWidget(icon_label)
        self.content_layout.addWidget(text_label, 1)
