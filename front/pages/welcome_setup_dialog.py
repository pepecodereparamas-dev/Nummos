from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QLabel, QStackedWidget, QWidget,
    QPushButton, QDialog, QHBoxLayout
)
from PySide6.QtCore import Qt, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QIcon
from src.router import Router, Message
from front.pages.forms import MyCompanyForm, UserForm
from front.logo import Logo
from front.assets.paths import resource_path
from front.pages.about_dialog import AboutDialog


class WelcomeSetupDialog(QDialog):

    CARD_WIDTH = 380
    FORM_CARD_WIDTH = 460

    def __init__(self, backdrop: Logo):
        super().__init__(backdrop)
        self.backdrop = backdrop

        self.setModal(True)
        self.setObjectName("welcomeDialog")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint)

        self.fade_animation = QPropertyAnimation(self, b"windowOpacity")
        self.fade_animation.setDuration(300)
        self.fade_animation.setStartValue(0.0)
        self.fade_animation.setEndValue(1.0)
        self.fade_animation.setEasingCurve(QEasingCurve.Type.InOutQuad)

        self.router = Router()
        self._company_created = False
        self._user_created = False

        self.stack = QStackedWidget()
        self.stack.setObjectName("welcomeStack")

        self.stack.addWidget(self._build_welcome_page())

        self.company_form = MyCompanyForm()
        self.stack.addWidget(self._build_form_page(self.company_form))

        #self.user_form = UserForm()
        #self.stack.addWidget(self._build_form_page(self.user_form))

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.addWidget(self.stack)

        self.router.created.connect(self._on_created)


    def _build_welcome_page(self) -> QWidget:
        page = QWidget()
        page.setObjectName("welcomePage")

        outer_layout = QVBoxLayout(page)
        outer_layout.setAlignment(Qt.AlignCenter)

        card = QWidget()
        card.setObjectName("welcomeCard")
        card.setFixedWidth(self.CARD_WIDTH)

        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(28, 30, 28, 30)
        card_layout.setSpacing(16)
        card_layout.setAlignment(Qt.AlignCenter)

        title = QLabel("¡Bienvenido\na Nummos!")
        title.setObjectName("welcomeTitle")
        title.setAlignment(Qt.AlignCenter)

        icon_label = QLabel()
        icon = QIcon(resource_path("front/assets/icons/nummos_icon.ico"))
        icon_label.setPixmap(icon.pixmap(56, 56))
        icon_label.setAlignment(Qt.AlignCenter)

        subtitle = QLabel(
            "Antes de empezar, configura los datos de tu empresa."
        )
        subtitle.setObjectName("welcomeSubtitle")
        subtitle.setWordWrap(True)
        subtitle.setAlignment(Qt.AlignCenter)

        start_btn = QPushButton("Crear empresa")
        start_btn.setObjectName("welcomeActionButton")
        start_btn.setFixedWidth(150)
        start_btn.clicked.connect(lambda: self.stack.setCurrentIndex(1))

        about_btn = QPushButton("Acerca de...")
        about_btn.setObjectName("welcomeActionButton")
        about_btn.setFixedWidth(120)
        about_btn.clicked.connect(self._on_about_clicked)

        buttons_container = QWidget()
        buttons_container.setFixedWidth(self.CARD_WIDTH - 56)
        buttons_container.setObjectName("spacer")

        buttons_row = QHBoxLayout(buttons_container)
        buttons_row.setContentsMargins(0, 0, 0, 0)
        buttons_row.addWidget(start_btn)
        buttons_row.addStretch()
        buttons_row.addWidget(about_btn)

        card_layout.addWidget(title)
        card_layout.addWidget(icon_label)
        card_layout.addWidget(subtitle)
        card_layout.addSpacing(6)
        card_layout.addWidget(buttons_container)

        outer_layout.addWidget(card, 0, Qt.AlignCenter)

        return page
    

    def _build_form_page(self, form_widget: QWidget) -> QWidget:
        page = QWidget()
        page.setObjectName("welcomePage")

        outer_layout = QVBoxLayout(page)
        outer_layout.setContentsMargins(20, 20, 20, 20)
        outer_layout.setAlignment(Qt.AlignCenter)

        form_widget.setObjectName("welcomeFormCard")
        if hasattr(form_widget, "form_container"):
            form_widget.form_container.setStyleSheet("background: rgba(255, 255, 255, 30); border: none;")
        
        form_widget.setFixedWidth(self.FORM_CARD_WIDTH)

        outer_layout.addWidget(form_widget, 0, Qt.AlignCenter)

        return page


    def _on_created(self, model_name: str):
        if model_name == "MyCompany" and not self._company_created:
            self._company_created = True
            self.stack.setCurrentIndex(2)

        elif model_name == "User" and not self._user_created:
            self._user_created = True
            self.accept()


    def _on_about_clicked(self):
        dialog = AboutDialog(self)
        dialog.exec()


    def showEvent(self, event):
        super().showEvent(event)
        self.setGeometry(self.backdrop.geometry())
        self.setWindowOpacity(0.0)
        self.fade_animation.start()