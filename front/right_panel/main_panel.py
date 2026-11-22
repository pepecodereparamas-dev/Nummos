from PySide6.QtWidgets import (
    QMessageBox, QWidget, QVBoxLayout, QStackedWidget
)
from PySide6.QtCore import Slot, QObject
from front.pages.page_model import WelcomePage, Page
from front.pages.preferences_page import PreferencesPage
from src.router import Router, Message
from src.errors import PageError
from front.pages.details import (
    ClientDetailPage, ProductDetailPage, 
    UserDetailPage, MyCompanyDetailPage, 
    JobDetailPage, OperationDetailPage,
    MyUserDetailPage, InvoiceDetailPage
    )
from front.pages.forms import (
    ClientForm, ProductForm, UserForm,
     MyCompanyForm, JobForm, InvoiceForm
    )
from front.pages.tables import (
    ClientsPage, ProductsPage, 
    UsersPage, JobsPage,
    OperationsPage, AlbaranInvoicePage,
    InvoicePage
    )
from front.pages.group import GroupAlbaranesPage
from src.auth.log_session import Session


_BODY_PAGE_FACTORY = {
    "Mi Empresa::Mis datos": MyCompanyForm,
    "MyCompany::details": MyCompanyDetailPage,
    "Mi Empresa::Historial de operaciones": OperationsPage,
    "Albaranes::Nuevo albarán": InvoiceForm,
    "Albaranes::Ver albaranes": AlbaranInvoicePage,
    "Albaranes::Agrupar albaranes": GroupAlbaranesPage,
    "Facturas::Ver facturas": InvoicePage,
    "Invoice::details": InvoiceDetailPage,
    "Operation::details": OperationDetailPage,
    "Clientes::Nuevo cliente": ClientForm,
    "Clientes::Ver clientes": ClientsPage,
    "Client::details": ClientDetailPage,
    "Productos::Nuevo producto": ProductForm,
    "Productos::Ver productos": ProductsPage,
    "Product::details": ProductDetailPage,
    "Usuarios::Nuevo usuario": UserForm,
    "Usuarios::Ver usuarios": UsersPage,
    "Usuarios::Mi usuario": lambda: MyUserDetailPage(Session().get_user()),
    "User::details": UserDetailPage,
    "Trabajos::Nuevo trabajo": JobForm,
    "Trabajos::Ver trabajos": JobsPage,
    "Job::details": JobDetailPage,
    "Ajustes::Preferencias": PreferencesPage
}

class MainPanel(QWidget):
    def __init__(self):
        super().__init__()
        self.stack = QStackedWidget(self)
        self.page_manager = PageManager(self.stack)
        self.router = Router()

        #Connections
        self._signals = (
            "ok", "error", "open_page", "details"
            )
        self._methods = (
            "_show_router_ok", "_show_router_error", "_open_page", "_on_details"
            )
    
        for signal, method in zip(self._signals, self._methods):
            getattr(self.router, signal).connect(getattr(self, method))

        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(6)
        layout.addWidget(self.stack)


    @Slot(str, str)
    def _show_router_error(self, instruction: str, data: str):
        QMessageBox.warning(self, "Error", f"{instruction.capitalize()}\n{data}.")


    @Slot(str, str)
    def _show_router_ok(self, instruction: str, data: str):
        self.router.handle(Message(instruction="refresh"))
        QMessageBox.information(self, "Éxito", data)


    def _open_page(self, key: str, data: dict | None = None):
        try:
            self.page_manager.raise_page(key, data)

        except PageError as pe:
            QMessageBox.warning(self, "Error", str(pe))


    def _on_details(self, data: dict, model):
        key = f"{model.__name__}::details"
        self._open_page(key, data)


class PageManager():
    def __init__(self, stack: QStackedWidget):
        self.router = Router()
        self.stack = stack
        self._pages = {}
        self._history: list[WelcomePage|Page] = []

        self.welcome_page = WelcomePage()
        self._activate("Welcome", self.welcome_page)

        self.router.logout.connect(self._on_logout)
        self.router.close_request.connect(self._close_page)


    def _activate(self, key: str, page: Page):
        if key not in self._pages:
            self._pages[key] = page
            self.stack.addWidget(page)

        self.stack.setCurrentWidget(page)
        self._history.append(page)


    @staticmethod
    def _filter_page_key(key: str, data: dict | None = None):
        if not data:
            return key

        return f"{key}::{data.get('id')}"


    def raise_page(self, key: str, data: dict | None = None):
        page_key = self._filter_page_key(key, data)
        page = self._pages.get(page_key)

        if page is None:
            factory = _BODY_PAGE_FACTORY.get(key)

            if factory is None:
                raise PageError("Error al abrir la ventana. Inténtalo más tarde.")

            title = data.get('name') if data else self._parse_title(key)[1]

            body = factory(data) if data is not None else factory()
            page = Page(title, body, page_key)

        if page in self._history:
            self._history.remove(page)

        self._activate(page_key, page)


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

        return tuple(parts)


    def _on_logout(self):
        for key in list(self._pages.keys()):

            if key == "Welcome":
                continue

            self._close_page(key)

        self.stack.setCurrentWidget(self.welcome_page)