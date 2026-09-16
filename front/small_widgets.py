from PySide6.QtGui import QTextCharFormat, QColor, QIcon, QAction
from PySide6.QtWidgets import (
    QDateEdit, QCalendarWidget, QDoubleSpinBox, 
    QWidget, QLabel, QLineEdit, QHBoxLayout, QPushButton
    )
from PySide6.QtCore import QLocale, QDate, Qt


class Calendar(QDateEdit):
    def __init__(self):
        super().__init__()

        self.setCalendarPopup(True)
        self.setDate(QDate.currentDate())
        self.setDisplayFormat("dd/MM/yyyy")
        self.setMinimumDate(QDate.currentDate())

        calendar = self.calendarWidget()
        calendar.setFixedSize(300, 300)
        calendar.setMinimumSize(300, 300)
        calendar.setLocale(QLocale(QLocale.Spanish, QLocale.Spain))
        calendar.setFirstDayOfWeek(Qt.Monday)
        calendar.setGridVisible(True)
        calendar.setVerticalHeaderFormat(QCalendarWidget.NoVerticalHeader)

        self._selected_date_fmt = QTextCharFormat()
        self._selected_date_fmt.setBackground(QColor("#69ADB6"))
        self._selected_date_fmt.setForeground(QColor("white"))

        self._last_highlighted_date: QDate | None = None

        self._highlight_selected_date(self.date())
        self.dateChanged.connect(self._highlight_selected_date)

    def _highlight_selected_date(self, qdate: QDate):
        calendar = self.calendarWidget()

        if self._last_highlighted_date is not None:
            calendar.setDateTextFormat(self._last_highlighted_date, QTextCharFormat())

        calendar.setDateTextFormat(qdate, self._selected_date_fmt)
        self._last_highlighted_date = qdate



class Pricer(QDoubleSpinBox):
    def __init__(self):
        super().__init__()

        self.setDecimals(2)
        self.setMinimum(0.00)
        self.setMaximum(999999999.99)
        self.setSuffix(" €")
        self.setLocale(QLocale(QLocale.English, QLocale.UnitedStates))
        self.setMaximumWidth(120)



class PasswordSection(QWidget):
    def __init__(self, label_text: str, btn_text: str):
        super().__init__()

        self.container_layout = QHBoxLayout(self)
        
        self.password_input = QLineEdit()
        self.password_input.setMaxLength(255)
        self.password_input.setPlaceholderText("*")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setObjectName("passwordInput")

        self.password_label = QLabel(label_text)
        self.password_label.setObjectName("passwordLabel")

        self.password_btn = QPushButton(btn_text)
        self.password_btn.setObjectName("savePasswordBtn")

        self.toggle_pwd_action = QAction(self)
        self.toggle_pwd_action.setIcon(QIcon("front/assets/icons/eye_closed.png"))
        self.toggle_pwd_action.setToolTip("Mostrar/ocultar contraseña")
        self.password_input.addAction(self.toggle_pwd_action, QLineEdit.TrailingPosition)
        
        self.toggle_pwd_action.triggered.connect(self._toggle_password_visibility)

        for widget in (self.password_label, self.password_input, self.save_password_btn):
            self.container_layout.addWidget(widget)


    def _toggle_password_visibility(self):
        if self.pwd_input.echoMode() == QLineEdit.Password:
            self.pwd_input.setEchoMode(QLineEdit.Normal)
            self.toggle_pwd_action.setIcon(QIcon("front/assets/icons/eye_open.png"))

        else:
            self.pwd_input.setEchoMode(QLineEdit.Password)
            self.toggle_pwd_action.setIcon(QIcon("front/assets/icons/eye_closed.png"))