from PySide6.QtWidgets import (
    QMessageBox, QWidget, QVBoxLayout, QHBoxLayout, 
    QLabel,QPushButton, QStackedWidget
)
from PySide6.QtCore import Signal, Slot, QObject, Qt
from typing import TypeVar

from front.right_panel.welcome import Watermark, WelcomeLabel
from front.forms.client_form import ClientForm
from front.forms.user_form import UserForm
from front.pages.tables import ClientTable
from validation.schemas_out import ClientOUT
from src.router import Router
from src.errors import PageError

FORMS = TypeVar("FORMS", ClientForm, UserForm)


class Page(QWidget):
    close_requested = Signal()

    def __init__(self, title: str|None, body: QWidget):
        super().__init__()

        self.body = body
        self.root_layout = QVBoxLayout(self)
        self.root_layout.setContentsMargins(2, 2, 2, 2)
        self.root_layout.setSpacing(6)

        self.btn_layout = QHBoxLayout()
        self.btn_layout.setContentsMargins(2, 2, 2, 2)

        self.close_btn = QPushButton("Salir")
        self.close_btn.setObjectName("warning")
        self.close_btn.clicked.connect(self._to_close)

        if title:
            self.title = QLabel(title)
            self.title.setObjectName("pageTitle")
            self.title.setAlignment(Qt.AlignCenter)
            self.btn_layout.addWidget(self.title)

        self.btn_layout.addStretch()
        self.btn_layout.addWidget(self.close_btn)
        
        self.root_layout.addLayout(self.btn_layout)
        self.root_layout.addWidget(self.body)

    def _to_close(self):
        self.close_requested.emit()

        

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



class MainPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.stack = QStackedWidget(self)
        self.page_manager = PageManager(self.stack)
        self.router = Router()
        self.router.ok.connect(self._show_router_ok)
        self.router.error.connect(self._show_router_error)

        self.router.create_client.connect(self.open_page)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)
        layout.addWidget(self.stack)


    @Slot(str, str)
    def _show_router_error(self, instruction: str, data: str):
        QMessageBox.warning(self, "Error", f"Error al ejecutar '{instruction}',\n'{data}'.")


    @Slot(str, str)
    def _show_router_ok(self, instruction: str, data: str):
        QMessageBox.information(self, "Éxito", data)


    @Slot(str)
    def open_page(self, key: str):
        try:
            self.page_manager.raise_page(key)

        except PageError as pe:
            QMessageBox.warning(self, "Error", pe)



class PageManager():
    def __init__(self, stack: QStackedWidget):
        self.stack = stack
        self._pages = {}
        self._history: list[WelcomePage|Page] = []
        self._body_page_factories = {
                    "Clientes::Nuevo cliente": ClientForm,
                }

        self.welcome_page = WelcomePage()
        self._activate("Welcome", self.welcome_page)


    def _activate(self, key: str, page: Page):
        if key not in self._pages:
            self._pages[key] = page
            self.stack.addWidget(page)

        self.stack.setCurrentWidget(page)
        self._history.append(page)


    def raise_page(self, key: str):
        page = self._pages.get(key)

        if page is None:
            body = self._body_page_factories.get(key)
            
            if body is None:
                raise PageError("Error al abrir la ventana. Inténtalo más tarde.")

            body = body()
            title = self._parse_title(key)[1]
            page = Page(title, body)
            page.close_requested.connect(lambda: self._close_page(key))

        if page in self._history:
            self._history.remove(page)

        self._activate(key, page)


    def _close_page(self, key: str):
        page: QObject|None = self._pages.pop(key, None)

        if page is None:
            raise PageError("Error al cerrar la ventana.")

        self._history.remove(page)
        self.stack.removeWidget(page)
        page.deleteLater()

        self.stack.setCurrentWidget(self._history[-1])


    @staticmethod
    def _parse_title(title: str) -> tuple[str, str]:
        parts = title.split("::")

        if len(parts) != 2:
            raise PageError("Error al abrir la ventana. Inténtalo más tarde.")

        return parts[0], parts[1]



            




