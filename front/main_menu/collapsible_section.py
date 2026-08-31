from PySide6.QtWidgets import QWidget, QVBoxLayout, QToolButton, QSizePolicy
from PySide6.QtCore import Qt, Signal, QObject


class CollapsibleSection(QWidget):

    expanded = Signal(QObject)

    def __init__(self, title: str, parent=None):
        super().__init__(parent)
        self.setAttribute(Qt.WA_StyledBackground, True)

        self.toggle_button = QToolButton()
        self.toggle_button.setText(title)
        self.toggle_button.setCheckable(True)
        self.toggle_button.setChecked(False)
        self.toggle_button.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        self.toggle_button.setArrowType(Qt.RightArrow)
        self.toggle_button.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.toggle_button.clicked.connect(self._on_toggle)

        self.content = QWidget()
        self.content.setObjectName("collapsible")
        self.content_layout = QVBoxLayout(self.content)
        self.content_layout.setContentsMargins(20, 4, 4, 8)
        self.content_layout.setSpacing(4)
        self.content.setVisible(False)

        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self.toggle_button)
        root.addWidget(self.content)

    def add_widget(self, widget: QWidget):
        self.content_layout.addWidget(widget)

    def _on_toggle(self, checked: bool):
        self.content.setVisible(checked)
        self.toggle_button.setArrowType(Qt.DownArrow if checked else Qt.RightArrow)
        if checked:
            self.expanded.emit(self)

    def collapse(self):
        self.toggle_button.setChecked(False)
        self.content.setVisible(False)
        self.toggle_button.setArrowType(Qt.RightArrow)
