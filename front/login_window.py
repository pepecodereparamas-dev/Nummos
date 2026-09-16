from PySide6.QtWidgets import (
    QLabel, QVBoxLayout, QLineEdit, QVBoxLayout,
    QDialog, QFormLayout, QHBoxLayout, QPushButton
)
from PySide6.QtCore import Qt, QObject, QPropertyAnimation, QEasingCurve
from PySide6.QtGui import QIcon, QAction
from database.models import User
from src.router import Router, Message
from src.auth.auth_manager import has_any_user
from front.pages.forms import FirstUserForm
from front.logo import Logo
from src.auth.log_session import Session


class LogInWindow(QDialog):
    def __init__(self, parent: Logo):
        super().__init__(parent)
        self.setFixedSize(400, 300)
        self.setModal(True)
        self.setObjectName("loginForm")
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint)

        self.fade_animation = QPropertyAnimation(self, b"windowOpacity")
        self.fade_animation.setDuration(300)
        self.fade_animation.setStartValue(0.0)
        self.fade_animation.setEndValue(1.0)
        self.fade_animation.setEasingCurve(QEasingCurve.Type.InOutQuad)

        self.router = Router()
        self.root_layout = QVBoxLayout(self)
        self.root_layout.setContentsMargins(10, 10, 10, 10)
        self.root_layout.setObjectName("loginLayout")

        self.form_layout = QFormLayout()
        self.form_layout.setContentsMargins(4, 4, 4, 4)

        if not has_any_user():
            FirstUserForm()
            
        else:
            self._create()
            self._connect()
            self._build()


    def _section(self, label_text: str, input_text: str) -> tuple[QObject, ...]:
        label = QLabel(f"{label_text}")
        label.setObjectName("loginLabel")
        label.setAlignment(Qt.AlignLeft)

        input = QLineEdit()
        input.setPlaceholderText(f"Ingresa tu {input_text}...")

        layout = QVBoxLayout()
        layout.setContentsMargins(4, 4, 4, 4)
        layout.setSpacing(8)

        return (label, input, layout)


    def _create(self):
        self.login_label = QLabel("Login")
        self.login_label.setObjectName("loginTitle")
        self.login_label.setAlignment(Qt.AlignCenter)

        self.label_layout = QHBoxLayout()
        self.label_layout.setContentsMargins(4, 4, 4, 4)
        self.label_layout.setSpacing(8)

        self.email_label, self.email_input, self.email_layout = self._section("Email", "correo electrónico")
        self.pwd_label, self.pwd_input, self.pwd_layout = self._section("Password", "contraseña")

        self.pwd_input.setEchoMode(QLineEdit.EchoMode.Password)

        self.toggle_pwd_action = QAction(self)
        self.toggle_pwd_action.setIcon(QIcon("front/assets/icons/eye_closed.png"))
        self.toggle_pwd_action.setToolTip("Mostrar/ocultar contraseña")
        self.pwd_input.addAction(self.toggle_pwd_action, QLineEdit.TrailingPosition)

        self.login_btn = QPushButton("Login")
        self.login_btn.setObjectName("loginButton")

        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.setObjectName("loginButton")

        self.btn_layout = QHBoxLayout()
        self.btn_layout.setContentsMargins(4, 4, 4, 4)
        self.btn_layout.setSpacing(8)


    def _connect(self):
        self.login_btn.clicked.connect(self._on_login)
        self.cancel_btn.clicked.connect(self._on_cancel)
        self.router.login_ok.connect(self._on_login_ok)
        self.toggle_pwd_action.triggered.connect(self._toggle_password_visibility)


    def _on_login(self):
        data = {
            "email": self.email_input.text().strip(),
            "password": self.pwd_input.text(),
        }
        self.router.handle(Message("login", data=data, model=User))


    def _on_cancel(self):
        self.reject()


    def _on_login_ok(self, user_data: dict):
        Session().login(user_data)
        self.router.handle(Message("refresh"))
        self.accept()

        for input in (self.email_input, self.pwd_input):
            input.clear()

        self.email_input.setFocus()
        


    def _toggle_password_visibility(self):
        if self.pwd_input.echoMode() == QLineEdit.Password:
            self.pwd_input.setEchoMode(QLineEdit.Normal)
            self.toggle_pwd_action.setIcon(QIcon("front/assets/icons/eye_open.png"))

        else:
            self.pwd_input.setEchoMode(QLineEdit.Password)
            self.toggle_pwd_action.setIcon(QIcon("front/assets/icons/eye_closed.png"))


    def _build(self):
        elements = {
            "email_layout": ("email_label", "email_input"),
            "pwd_layout": ("pwd_label", "pwd_input")
        }

        for layout, (label, input) in elements.items():
            layout = getattr(self, layout)
            layout.addWidget(getattr(self, label), 0, Qt.AlignLeft)
            layout.addWidget(getattr(self, input))

        self.btn_layout.addWidget(self.login_btn)
        self.btn_layout.addStretch()
        self.btn_layout.addWidget(self.cancel_btn)

        self.label_layout.addStretch()
        self.label_layout.addWidget(self.login_label)
        self.label_layout.addStretch()

        rows = ("label_layout", "email_layout", "pwd_layout", "btn_layout")
        for row in rows:
            self.form_layout.addRow(getattr(self, row))

        self.root_layout.addStretch()
        self.root_layout.addLayout(self.form_layout)
        self.root_layout.addStretch()


    def showEvent(self, event):
        super().showEvent(event)
        self._center_on_parent()
        self.setWindowOpacity(0.0)
        self.fade_animation.start()

    
    def _center_on_parent(self):
        screen = self.screen()
        if screen is None:
            from PySide6.QtGui import QGuiApplication
            screen = QGuiApplication.primaryScreen()

        geo = screen.availableGeometry()
        x = geo.center().x() - self.width() // 2
        y = geo.center().y() - self.height() // 2
        self.move(x, y)