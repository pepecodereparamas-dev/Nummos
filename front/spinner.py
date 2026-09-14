from PySide6.QtWidgets import QLabel
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QPainter, QPen, QColor


class Spinner(QLabel):
    def __init__(self, parent=None, size: int = 48, line_width: int = 4):
        super().__init__(parent)
        self._line_width = line_width
        self._angle = 0

        self.setFixedSize(size, size)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._rotate)
        self._timer.setInterval(16)

    def start(self):
        self.show()
        self.raise_()
        self._timer.start()

    def stop(self):
        self._timer.stop()
        self.hide()

    def _rotate(self):
        self._angle = (self._angle + 6) % 360
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        pen = QPen(QColor("#2D7DFF"))
        pen.setWidth(self._line_width)
        pen.setCapStyle(Qt.RoundCap)
        painter.setPen(pen)

        margin = self._line_width
        rect = self.rect().adjusted(margin, margin, -margin, -margin)
        span_angle = 270 * 16
        start_angle = -self._angle * 16
        painter.drawArc(rect, start_angle, span_angle)
