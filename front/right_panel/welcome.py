from PySide6.QtWidgets import QLabel,  QGraphicsOpacityEffect
from PySide6.QtGui import QPixmap, QPainter, QRadialGradient, QColor
from PySide6.QtCore import Qt, QPointF
from front.assets.texts import WELCOME_TEXT
from front.assets.paths import resource_path


def fade_edges(pixmap: QPixmap) -> QPixmap:
    faded = QPixmap(pixmap.size())
    faded.fill(Qt.GlobalColor.transparent)

    gradient = QRadialGradient(QPointF(faded.rect().center()), faded.width() / 2)
    gradient.setColorAt(0.0, QColor(0, 0, 0, 255))
    gradient.setColorAt(0.5, QColor(0, 0, 0, 255))
    gradient.setColorAt(1.0, QColor(0, 0, 0, 0))

    painter = QPainter(faded)
    painter.drawPixmap(0, 0, pixmap)
    painter.setCompositionMode(QPainter.CompositionMode.CompositionMode_DestinationIn)
    painter.fillRect(faded.rect(), gradient)
    painter.end()

    return faded


class Watermark(QLabel):
        def __init__(self, parent= None):
            super().__init__(parent)

            self.setObjectName("watermark")

            pixmap = QPixmap(resource_path("front/assets/icons/logo_nummos.png"))
            self.setPixmap(fade_edges(pixmap.scaled(
                500, 500, Qt.KeepAspectRatio, Qt.SmoothTransformation
            )))

            effect = QGraphicsOpacityEffect(self)
            effect.setOpacity(0.18)
            self.setGraphicsEffect(effect)
            self.setAlignment(Qt.AlignCenter)



class WelcomeLabel(QLabel):
    def __init__(self, parent= None):
        super().__init__(parent)

        self.setObjectName("welcomeLabel")
        self.setText(WELCOME_TEXT)
        self.setTextFormat(Qt.RichText)
        self.setWordWrap(True)
        self.setAlignment(Qt.AlignCenter)