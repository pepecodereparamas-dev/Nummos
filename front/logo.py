from PySide6.QtWidgets import QLabel, QGraphicsBlurEffect
from PySide6.QtGui import QPixmap
from PySide6.QtCore import Qt, QPropertyAnimation
from front.spinner import Spinner
from front.assets.paths import resource_path


class Logo(QLabel):
    def __init__(self):
        super().__init__()

        self.setWindowFlag(Qt.WindowType.FramelessWindowHint)

        pixmap = QPixmap(resource_path("front/assets/icons/logo_nummos.png"))
        self.setPixmap(pixmap)
        self.setScaledContents(True)

        self.resize(500, 500)

        self.blur = QGraphicsBlurEffect()
        self.blur.setBlurRadius(0)
        self.setGraphicsEffect(self.blur)

        self.spinner = Spinner(self, size=64)
        self.spinner.hide()
        self._center_spinner()

        self.animation = QPropertyAnimation(self.blur, b"blurRadius")
        self.animation.setDuration(500)

    def showEvent(self, event):
        super().showEvent(event)
        self._center_window()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self._center_spinner()

    def _center_window(self):
        screen = self.screen()
        geometry = screen.availableGeometry()

        size = int(min(geometry.width(), geometry.height()) * 0.80)
        size = max(400, min(size, 700))

        self.resize(size, size)

        self.move(
            geometry.center().x() - self.width() // 2,
            geometry.center().y() - self.height() // 2
        )

    def _center_spinner(self):
        x = (self.width() - self.spinner.width()) // 2
        y = (self.height() - self.spinner.height()) // 2
        self.spinner.move(x, y)

    def set_blur(self, radius: int):
        self.blur.setBlurRadius(radius)

    def start_loading(self):
        self._center_spinner()
        self.spinner.start()

    def start_animation(
        self,
        end_value: int,
        start_value: int | None = None
    ):
        self.animation.stop()
        self.animation.setStartValue(
            start_value if start_value is not None
            else self.blur.blurRadius()
        )
        self.animation.setEndValue(end_value)
        self.animation.start()

    def stop_loading(self):
        self.spinner.stop()