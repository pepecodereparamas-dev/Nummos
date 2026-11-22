from pathlib import Path
from front.assets.paths import resource_path


_DOWN_ARROW = Path(resource_path("front/assets/icons/down_arrow.png")).as_posix()
_LEFT_ARROW = Path(resource_path("front/assets/icons/left_arrow.png")).as_posix()
_UP_ARROW = Path(resource_path("front/assets/icons/up_arrow.png")).as_posix()


def build_stylesheet(theme: dict) -> str:
    return f"""
    /* ============================================================== */
    /*                             BASE                               */
    /* ============================================================== */

    QWidget {{
        background-color: {theme['background']};
        color: {theme['text']};
    }}

    QWidget#sidebarContainer {{
        background-color: {theme['sidebar_bg']};
        color: {theme['text']};
        border: none;
        border-radius: 8px;
    }}

    QWidget#tableContainer {{
        background-color: {theme['background']};
        color: {theme['text']};
        border-radius: 6px;
    }}

    QWidget#userContainer {{
        background-color: rgba(255, 255, 255, 100);
        border-radius: 6px;
    }}

    QWidget#formCard {{
        background-color: {theme['form_background']};
        border: 2px solid {theme['border']};
        border-radius: 12px;
        padding: 24px;
    }}

    QWidget#collapsible {{
        background-color: {theme['background']};
        border-top-left-radius: 0px;
        border-top-right-radius: 0px;
        border-bottom-left-radius: 6px;
        border-bottom-right-radius: 6px;
    }}

    QWidget#spacer {{
        background-color: transparent;
    }}

    QCheckBox {{
        background-color: transparent;
    }}

    CollapsibleSection {{
        background-color: {theme['sidebar_bg']};
    }}

    QStackedWidget {{
        background-color: transparent;
    }}

    /* ============================================================== */
    /*                           LABELS                               */
    /* ============================================================== */

    QLabel {{
        background-color: transparent;
        color: {theme['text']};
        font-size: 17px;
        font-weight: 500;
        padding: 2px 0px;
    }}

    QLabel#qtyValueLabel {{
        font-size: 13px;
        font-weight: 400;
        color: {theme['text']};
        padding: 0px;
    }}

    QLabel#title {{
        background-color: {theme['sidebar_bg']};
        font-size: 28px;
        font-weight: 600;
        color: {theme['text']};
        border-radius: 8px;
    }}

    QLabel#subtitle {{
        background-color: {theme['sidebar_bg']};
        font-size: 28px;
        font-weight: 600;
        color: {theme['text']};
        padding: 14px 24px;
    }}

    QLabel#sidebarLink {{
        background-color: {theme['sidebar_bg']};
        font-size: 14px;
        font-weight: 600;
        color: {theme['text']};
        padding: 14px 24px;
    }}

    QLabel#contact {{
        background-color: {theme['sidebar_bg']};
        font-size: 18px;
        font-weight: 600;
        color: {theme['text']};
        padding: 14px 24px;
    }}

    QLabel#welcomeLabel {{
        background-color: transparent;
        font-size: 14px;
        color: {theme['text']};
    }}

    QLabel#infoLabel {{
        background-color: {theme['accent_pressed']};
        font-size: 14px;
        color: {theme['warning_text']};
        border-top-left-radius: 6px;
        border-top-right-radius: 0px;
        border-bottom-left-radius: 6px;
        border-bottom-right-radius: 0px;
    }}

    QLabel#infoAmount {{
        background-color: {theme['accent']};
        font-size: 14px;
        color: {theme['surface']};
        border-top-left-radius: 0px;
        border-top-right-radius: 6px;
        border-bottom-left-radius: 0px;
        border-bottom-right-radius: 6px;
    }}

    QLabel#pageTitle {{
        background-color: transparent;
        font-size: 28px;
        font-weight: 600;
        color: {theme['text']};
    }}

    QLabel#hint {{
        color: {theme['text_muted']};
        font-size: 11px;
    }}

    QLabel#passwordLabel {{
        min-width: 90px;
    }}

    QLabel#formFieldLabel {{
        color: {theme['text_muted']};
        font-size: 11px;
        font-weight: 600;
        padding: 0px;
    }}

    QLabel#totalAmount {{
        font-size: 18px;
        font-weight: 700;
        color: {theme['accent_pressed']};
        padding: 4px 0px 0px 0px;
    }}

    QLabel#tableTitle {{
        font-size: 15px;
        font-weight: 600;
        border-radius: 10px;
        color: {theme['text']};
        padding: 4px 8px;
    }}

    QLabel[inactive="true"] {{
        color: {theme['text_muted']};
        text-decoration: line-through;
    }}

    QLabel#okLabel {{
        background-color: transparent;
    }}

    /* ============================================================== */
    /*                            WELCOME                             */
    /* ============================================================== */

    QDialog#welcomeDialog {{
        background-color: rgba(15, 15, 20, 175);
    }}

    QStackedWidget#welcomeStack {{
        background: transparent;
        border: none;
    }}

    QWidget#welcomePage {{
        background: transparent;
    }}

    QWidget#welcomeCard {{
        background: rgba(255, 255, 255, 30);
        border: 1px solid rgba(255, 255, 255, 45);
        border-radius: 14px;
    }}

    QLabel#welcomeTitle {{
        background: transparent;
        font-size: 30px;
        font-weight: 700;
        color: {theme['text']};
    }}

    QLabel#welcomeSubtitle {{
        background: rgba(255, 255, 255, 100);
        border-radius: 6px;
        font-size: 15px;
        font-weight: 400;
        color: {theme['text']};
        padding: 14px 18px;
    }}

    QScrollArea#welcomeScroll, QScrollArea#welcomeScroll > QWidget {{
        background: transparent;
        border: none;
    }}

    QWidget#welcomeFormCard {{
        background: rgba(255, 255, 255, 30);
        border: 1px solid rgba(255, 255, 255, 45);
        border-radius: 14px;
    }}

    QPushButton#welcomeActionButton {{
        background: rgba(255, 255, 255, 45);
        border: 1px solid rgba(255, 255, 255, 50);
        border-radius: 8px;
        color: {theme['text']};
        font-weight: 600;
        padding: 6px 16px;
    }}

    QPushButton#welcomeActionButton:hover {{
        background: rgba(255, 255, 255, 65);
    }}

    QPushButton#welcomeActionButton:pressed {{
        background: rgba(255, 255, 255, 90);
    }}

    /* ============================================================== */
    /*                            LOGIN                               */
    /* ============================================================== */

    QLabel#icon {{
        padding: 0px;
        margin: 0px;
        border: none;
        background: transparent;
    }}

    QDialog#loginForm {{
        background-color: transparent;
    }}

    QLabel#loginTitle {{
        background-color: transparent;
        font-size: 34px;
        font-weight: 600;
        color: {theme['text']};
    }}

    QLabel#loginLabel {{
        background: rgba(255, 255, 255, 100);
        border: 1px solid rgba(255, 255, 255, 50);
        font-size: 20px;
        font-weight: 400;
        color: {theme['text']};
        border-radius: 6px;
    }}

    QLabel#loggedUser {{
        background-color: transparent;
        font-size: 20px;
        font-weight: 600;
        color: {theme['text']};
    }}

    QPushButton#loginButton {{
        background: rgba(255, 255, 255, 45);
        border: 1px solid rgba(255, 255, 255, 50);
        border-radius: 8px;
        color: white;
        padding: 6px 16px;
    }}

    QPushButton#loginButton:hover {{
        background: rgba(255, 255, 255, 10);
    }}

    QPushButton#loginButton:pressed {{
        background: rgba(255, 255, 255, 150);
    }}

    /* ============================================================== */
    /*                QLineEdit | QComboBox | QTextEdit               */
    /* ============================================================== */

    QLineEdit {{
        background-color: {theme['surface']};
        border: 1px solid {theme['border']};
        border-radius: 6px;
    }}

    QLineEdit:focus {{
        border: 1px solid {theme['border_focus']};
    }}

    QLineEdit#passwordInput {{
        max-width: 350px;
        min-width: 350px;
    }}

    QLineEdit#clientSelect {{
        min-width: 200px;
        border-top-left-radius: opx;
        border-top-right-radius: 6px;
        border-bottom-left-radius: 0px;
        border-bottom-right-radius: 6px;
    }}

    QTextEdit {{
        background-color: {theme['sidebar_bg']};
        border-radius: 6px;
    }}

    QDoubleSpinBox {{
        background-color: {theme['accent']};
        color: {theme['warning_text']};
    }}

    QComboBox {{
        background-color: {theme['surface']};
        border: 1px solid {theme['border']};
        border-radius: 6px;
        padding: 4px 8px;
    }}

    QComboBox:focus {{
        border: 1px solid {theme['border_focus']};
    }}

    QComboBox QAbstractItemView {{
        background-color: {theme['surface']};
        border: 1px solid {theme['border']};
        border-radius: 8px;
        outline: none;
        selection-background-color: {theme['accent_pressed']};
        selection-color: {theme['text']};
        padding: 4px;
    }}

    QComboBox QAbstractItemView::item {{
        padding: 6px 10px;
        border-radius: 6px;
        min-height: 24px;
        color: {theme['text']};
    }}

    QComboBox QAbstractItemView::item:hover {{
        background-color: {theme['accent']};
    }}

    QComboBox QAbstractItemView::item:pressed {{
        background-color: {theme['accent_pressed']};
    }}

    QComboBox QAbstractItemView::item:selected {{
        background-color: {theme['accent_pressed']};
        border: 1px solid {theme['accent']};
        border-radius: 6px;
        color: {theme['warning_text']};
    }}

    QComboBox::drop-down {{
        subcontrol-origin: padding;
        subcontrol-position: top right;
        width: 24px;
        border: none;
        background-color: transparent;
    }}

    QComboBox::down-arrow {{
        image: url({_DOWN_ARROW});
        width: 10px;
        height: 10px;
    }}

    QComboBox::down-arrow:on {{
        image: url({_LEFT_ARROW});
        width: 10px;
        height: 10px;
    }}

    QComboBox#popupUpCombo::down-arrow {{
        image: url({_UP_ARROW});
    }}

    QComboBox#popupUpCombo::down-arrow:on {{
        image: url({_LEFT_ARROW});
    }}

    /* ============================================================== */
    /*                          BUTTONS                               */
    /* ============================================================== */

    QPushButton {{
        background-color: {theme['accent']};
        color: {theme['surface']};
        border: none;
        border-radius: 10px;
        padding: 14px 24px;
        font-size: 14px;
        font-weight: 600;
    }}

    QPushButton:hover {{
        background-color: {theme['accent_hover']};
    }}

    QPushButton:pressed {{
        background-color: {theme['accent_pressed']};
    }}

    QPushButton:disabled {{
        background-color: {theme['surface']};
        color: {theme['warning_text']};
    }}

    QPushButton#secondary {{
        background-color: transparent;
        color: {theme['text']};
        border: 1px solid {theme['border']};
        border-radius: 10px;
        padding: 10px 16px;
        font-size: 13px;
        font-weight: 600;
    }}

    QPushButton#secondary:hover {{
        background-color: {theme['surface']};
    }}

    QPushButton#warning {{
        background-color: {theme['warning']};
        color: {theme['warning_text']};
    }}

    QPushButton#warning:hover {{
        background-color: {theme['warning_hover']};
        color: {theme['warning_text']};
    }}

    QPushButton#warning:pressed {{
        background-color: {theme['warning_pressed']};
        color: {theme['warning_text']};
    }}

    QPushButton#topBarBtn {{
        background-color: {theme['accent']};
        color: {theme['warning_text']};
    }}

    QPushButton#topBarBtn:hover {{
        background-color: {theme['accent_hover']};
        color: {theme['warning_text']};
    }}

    QPushButton#topBarBtn:pressed {{
        background-color: {theme['accent_pressed']};
        color: {theme['warning_text']};
    }}

    QPushButton#savePasswordBtn, QPushButton#clientSelectBtn {{
        max-width: 65px;
        min-width: 65px;
    }}

    QPushButton#iconBtn {{
        background: {theme['accent']};
        border-top-left-radius: 6px;
        border-top-right-radius: 0px;
        border-bottom-left-radius: 6px;
        border-bottom-right-radius: 0px;
    }}

    QPushButton#iconBtn:hover {{
        background: {theme['accent_hover']};
    }}

    QPushButton#iconBtn:pressed {{
        background: {theme['accent_pressed']};
    }}

    QWidget#booleanWidget {{
        background-color: transparent;
        border-radius: 8px;
    }}

    QPushButton#booleanBtn1, QPushButton#booleanBtn0 {{
        background-color: {theme['form_background']};
        color: {theme['text_muted']};
        border: none;
        border-radius: 6px;
        padding: 8px 16px;
        font-weight: 600;
    }}

    QPushButton#booleanBtn1 {{
        background-color: {theme['ok']};
        color: {theme['warning_text']};
    }}

    QPushButton#booleanBtn0 {{
        background-color: {theme['warning']};
        color: {theme['warning_text']};
    }}

    QPushButton#booleanBtn1:hover, QPushButton#booleanBtn0:hover {{
        border: 1px solid {theme['border_focus']};
    }}

    QPushButton#relationSelectBtn {{
        border-radius: 6px;
        padding: 4px 10px;
        font-size: 13px;
    }}

    QPushButton#logout {{
        background-color: rgba(255, 255, 255, 80);
        border: 2px solid {theme['warning']};
        color: {theme['warning']};
        padding: 4px 10px;
        font-size: 15px;
        border-radius: 10px;
    }}

    QPushButton#logout:hover {{
        background-color: rgba(255, 255, 255, 150);
        border: 2px solid {theme['warning_hover']};
    }}

    QPushButton#logout:pressed {{
        background-color: rgba(255, 255, 255, 200);
        border: 2px solid {theme['warning_pressed']};
    }}

    QToolButton {{
        background-color: {theme['sidebar_bg']};
        border: none;
        border-radius: 6px;
        padding: 10px 12px;
        font-size: 14px;
        font-weight: 600;
        text-align: left;
        color: {theme['text']};
    }}

    QToolButton:hover {{
        background-color: {theme['surface']};
    }}

    QToolButton:checked {{
        background-color: {theme['surface']};
        color: {theme['accent_pressed']};
        border-top-left-radius: 6px;
        border-top-right-radius: 6px;
        border-bottom-left-radius: 0px;
        border-bottom-right-radius: 0px;
    }}

    QToolButton#qtyStepBtn {{
        background-color: {theme['surface']};
        border: 1px solid {theme['border']};
        border-radius: 6px;
        color: {theme['border_focus']};
        font-weight: 700;
        padding: 2px 6px;
        min-width: 20px;
    }}

    QToolButton#qtyStepBtn:hover {{
        background-color: {theme['border_focus']};
        color: {theme['surface']};
    }}

    QToolButton#qtyStepBtn:pressed {{
        background-color: {theme['accent_pressed']};
        color: {theme['surface']};
    }}

    QToolButton#qtyStepBtn:disabled {{
        background-color: {theme['sidebar_bg']};
        color: {theme['text_muted']};
        border-color: {theme['sidebar_bg']};
    }}

    QToolButton#rowDeleteBtn {{
        background-color: transparent;
        border: none;
        color: {theme['text_muted']};
        font-size: 15px;
        padding: 4px;
    }}

    QToolButton#rowDeleteBtn:hover {{
        color: {theme['warning']};
        background: rgba(255, 255, 255, 45);
    }}

    QToolButton#rowDeleteBtn:pressed {{
        color: {theme['warning_pressed']};
        background: rgba(255, 255, 255, 100);
    }}

    /* ============================================================== */
    /*                            CONTAINERS                          */
    /* ============================================================== */

    QWidget#totalsCard {{
        background-color: {theme['form_background']};
        border-radius: 10px;
    }}

    /* ============================================================== */
    /*                              QMENU                             */
    /* ============================================================== */

    QMenu {{
        background-color: {theme['sidebar_bg']};
        border: 1px solid {theme['border']};
        border-radius: 6px;
        padding: 6px;
    }}
    QMenu::item {{
        padding: 8px 24px;
        margin: 2px 0px;
        border-radius: 4px;
    }}
    QMenu::item:selected {{
        background-color: rgba(255, 255, 255, 100);
        color: white;
    }}

    /* ============================================================== */
    /*                             TABLES                             */
    /* ============================================================== */

    QTableWidget#dataTable, QTableView#dataTable {{
        background-color: {theme['surface']};
        border: 1px solid {theme['border']};
        border-radius: 10px;
        gridline-color: {theme['border']};
        font-size: 13px;
    }}

    QTableWidget#dataTable::item, QTableView#dataTable::item {{
        padding: 6px 8px;
        border-radius: 6px;
    }}

    QTableWidget#dataTable::item:selected, QTableView#dataTable::item:selected {{
        background-color: {theme['accent']};
        color: {theme['surface']};
    }}

    QTableWidget#compactTable, QTableView#compactTable {{
        background-color: {theme['surface']};
        border: 1px solid {theme['border']};
        border-radius: 10px;
        gridline-color: {theme['border']};
        font-size: 13px;
    }}

    QTableWidget#compactTable::item, QTableView#compactTable::item {{
        padding: 3px 6px;
        border-radius: 6px;
    }}

    QTableWidget#compactTable::item:selected, QTableView#compactTable::item:selected {{
        background-color: {theme['accent']};
        color: {theme['surface']};
    }}

    QHeaderView::section {{
        background-color: {theme['sidebar_bg']};
        color: {theme['text']};
        padding: 8px;
        border: none;
        font-weight: 600;
    }}

    /* ============================================================== */
    /*                          SCROLLBAR                             */
    /* ============================================================== */

    QScrollBar:vertical {{
        background-color: {theme['surface']};
        width: 10px;
        margin: 0px;
        border-radius: 4px;
        border: none;
    }}

    QScrollBar::handle:vertical {{
        background-color: {theme['border']};
        border-radius: 5px;
        min-height: 30px;
    }}

    QScrollBar::handle:vertical:hover {{
        background-color: {theme['accent']};
    }}

    QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
        height: 0px;
        background: none;
        border: none;
    }}

    QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{
        background: none;
    }}

    /* ============================================================== */
    /*                          CALENDAR                              */
    /* ============================================================== */

    QCalendarWidget QWidget {{
        background-color: {theme['surface']};
    }}

    QCalendarWidget QWidget#qt_calendar_navigationbar {{
        background-color: {theme['sidebar_bg']};
    }}

    QCalendarWidget QToolButton {{
        background-color: transparent;
        color: {theme['text']};
        font-weight: 600;
    }}

    QCalendarWidget QToolButton:hover {{
        background-color: {theme['accent_hover']};
        color: {theme['surface']};
        border-radius: 6px;
    }}

    QCalendarWidget QAbstractItemView:enabled {{
        color: {theme['text']};
        selection-background-color: {theme['border_focus']};
        selection-color: {theme['surface']};
    }}

    QCalendarWidget QAbstractItemView:disabled {{
        color: {theme['text_muted']};
    }}

    QCalendarWidget QTableView {{
        border: 1px solid {theme['border']};
        gridline-color: {theme['border']};
    }}

    QDateEdit:disabled {{
        background-color: {theme['surface']};
        color: {theme['warning_text']};
    }}

    /* ============================================================== */
    /*                            OTHERS                              */
    /* ============================================================== */

    QStackedWidget#statusPage {{
        background-color: transparent;
    }}
    """