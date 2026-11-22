from PySide6.QtWidgets import QLabel,  QGraphicsOpacityEffect
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt
from front.assets.texts import WELCOME_TEXT
from front.assets.paths import resource_path



class Watermark(QLabel):
        def __init__(self, parent= None):
            super().__init__(parent)

            self.setObjectName("watermark")

            pixmap = QPixmap(resource_path("front/assets/icons/company_logo.png"))
            self.setPixmap(pixmap.scaled(
                500, 500, Qt.KeepAspectRatio, Qt.SmoothTransformation
            ))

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