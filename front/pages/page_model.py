from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QToolButton
)
from PySide6.QtGui import QIcon
from PySide6.QtCore import Qt, Slot, QSize
from front.right_panel.welcome import Watermark, WelcomeLabel
from src.router import Router, Message
from front.assets.paths import resource_path



class Page(QWidget):

    _success_signals = ("created", "updated", "deleted")

    def __init__(self, title: str, body: QWidget, key: str):
        super().__init__()
        self.router = Router()

        for signal in self._success_signals:
            getattr(self.router, signal).connect(self._success_close_request)

        self.title = title
        self.body = body
        self.key = key
        self.root_layout = QVBoxLayout(self)
        self.root_layout.setContentsMargins(2, 2, 2, 2)
        self.root_layout.setSpacing(6)

        self.btn_layout = QHBoxLayout()
        self.btn_layout.setContentsMargins(2, 2, 2, 2)

        self.close_btn = QToolButton()
        self.close_btn.setObjectName("rowDeleteBtn")
        self.close_btn.setIcon(QIcon(resource_path("front/assets/icons/close_icon.png")))
        self.close_btn.setIconSize(QSize(18, 18))
        self.close_btn.setToolTip("Salir")
        self.close_btn.clicked.connect(self._to_close)

        self.title = QLabel(self.title)
        self.title.setObjectName("pageTitle")
        self.title.setAlignment(Qt.AlignCenter)
        self.btn_layout.addWidget(self.title)

        self.btn_layout.addStretch()
        self.btn_layout.addWidget(self.close_btn)
        
        self.root_layout.addLayout(self.btn_layout)
        self.root_layout.addWidget(self.body)
        
 
    @Slot(str)
    @Slot(int)
    @Slot(int, object)
    def _success_close_request(self, reference: int|str, model: type|None = None):
        body_model = getattr(self.body, "model", None)

        if isinstance(reference, str):

            if body_model is not None and body_model.__name__ == reference:
                self._to_close()

        elif isinstance(reference, int):

            if model is None or body_model is None or model == body_model:

                if self.key.endswith(f'::{reference}'):
                    self._to_close()



    def _to_close(self):
        for signal in self._success_signals:
            getattr(self.router, signal).disconnect(self._success_close_request)

        self.router.handle(Message("close_request", self.key))



class WelcomePage(QWidget):
    def __init__(self):
        super().__init__()

        self.watermark = Watermark(self)
        self.welcome_label = WelcomeLabel(self)
        self.watermark.lower()
        self.welcome_label.raise_()


    def resizeEvent(self, event):
        self.watermark.resize(self.size())
        margin_x = self.width() // 8
        self.welcome_label.setGeometry(
            margin_x, 30, self.width() - 2 * margin_x, self.height() - 60
        )
        super().resizeEvent(event)