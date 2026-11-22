from PySide6.QtGui import QPixmap, QPainter
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QWidget, QLabel, QHBoxLayout


def load_icon(path: str, size: int = 20, dpr: int = 2) -> QPixmap:
    src = QPixmap(path)

    canvas = QPixmap(size * dpr, size * dpr)
    canvas.fill(Qt.transparent)

    scaled = src.scaled(
        size * dpr, size * dpr,
        Qt.KeepAspectRatio, Qt.SmoothTransformation
    )

    painter = QPainter(canvas)
    x = (canvas.width() - scaled.width()) // 2
    y = (canvas.height() - scaled.height()) // 2
    painter.drawPixmap(x, y, scaled)
    painter.end()

    canvas.setDevicePixelRatio(dpr)
    return canvas


class ContactBox(QWidget):
    def __init__(self, icon_path: str, text: str):
        super().__init__()

        self.content_layout = QHBoxLayout(self)
        self.content_layout.setContentsMargins(10, 0, 5, 0)
        self.content_layout.setSpacing(8)

        ICON_SIZE = 20

        icon_label = QLabel()
        icon_label.setObjectName("icon")
        icon_label.setFixedSize(ICON_SIZE, ICON_SIZE)
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet("background: transparent; border: none;")
        icon_label.setPixmap(load_icon(icon_path, ICON_SIZE))

        text_label = QLabel(text)
        text_label.setObjectName("sidebarLink")

        self.content_layout.addWidget(icon_label, 0, Qt.AlignVCenter)
        self.content_layout.addWidget(text_label, 1)
        self.content_layout.addStretch()