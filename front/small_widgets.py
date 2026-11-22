from PySide6.QtGui import QTextCharFormat, QColor
from PySide6.QtWidgets import (
    QDateEdit, QCalendarWidget, QDoubleSpinBox, QButtonGroup,
    QWidget, QHBoxLayout, QPushButton, QComboBox
    )
from PySide6.QtCore import (
    QLocale, QDate, Qt, QPoint
    )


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



class BooleanButton(QWidget):

    def __init__(self, btn_1_txt: str, btn_0_txt: str, initial: bool = False):
        super().__init__()

        self.setObjectName("booleanWidget")

        self._root_layout = QHBoxLayout(self)
        self._root_layout.setContentsMargins(2, 2, 2, 2)

        self.first_button = QPushButton(btn_1_txt)
        self.first_button.setObjectName("booleanBtn1")
        self.first_button.setCheckable(True)

        self.second_button = QPushButton(btn_0_txt)
        self.second_button.setObjectName("booleanBtn0")
        self.second_button.setCheckable(True)

        self._group = QButtonGroup(self)
        self._group.setExclusive(True)
        self._group.addButton(self.first_button)
        self._group.addButton(self.second_button)

        self._root_layout.addWidget(self.first_button)
        self._root_layout.addWidget(self.second_button)
        self._root_layout.addStretch()

        (self.second_button if initial else self.first_button).setChecked(True)