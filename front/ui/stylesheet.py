def build_stylesheet(theme: dict) -> str:
    return f"""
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
        border-bottom-right-radius: 6px;;
    }}

    QWidget#spacer {{
        background-color: transparent;
    }}

    QCheckBox {{
        background-color: transparent;
    }}

    QLabel {{
        background-color: transparent;
        color: {theme['text']};
        font-size: 17px;
        font-weight: 500;
        padding: 2px 0px;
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
        color: gray; 
        font-size: 11px;
    }}

    QTableWidget#dataTable::item, QTableView#dataTable::item {{
        padding: 3px 6px;
        border-radius: 6px;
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

    QToolButton#rowDeleteBtn {{
        background-color: transparent;
        border: none;
        color: {theme['text_muted']};
        font-size: 15px;
        padding: 4px;
    }}

    QToolButton#rowDeleteBtn:hover {{
        color: {theme['warning']};
        background-color: transparent;
    }}

    QToolButton#rowDeleteBtn:pressed {{
        color: {theme['warning_pressed']};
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

    QLineEdit, QComboBox {{
        background-color: {theme['surface']};
        border: 1px solid {theme['border']};
    }}

    QLineEdit:focus, QComboBox:focus {{
        border: 1px solid {theme['border_focus']};
    }}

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

    QPushButton#loginButton {{
        background: rgba(255, 255, 255, 25);
        border: 1px solid rgba(255, 255, 255, 50);
        border-radius: 8px;
        color: white;
        padding: 6px 16px;
    }}

    QPushButton#loginButton:hover {{
        background: rgba(255, 255, 255, 45);
    }}

    QPushButton#loginButton:pressed {{
        background: rgba(255, 255, 255, 100);
    }}
        
    QToolButton {{
        background-color: transparent;
        border: none;
        border-radius: 10px;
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

    QPushButton:disabled {{
        background-color: {theme['sidebar_bg']};
        color: {theme['warning_text']};
    }}

    QLabel#passwordLabel {{
        max-width: 60px;
        min-width: 60px;
    }}

    QLineEdit#passwordInput, QLineEdit#clientSelect {{
        max-width: 350px;
        min-width: 350px;
    }}

    QPushButton#savePasswordBtn, QPushButton#clientSelectBtn {{
        max-width: 65px;
        min-width: 65px;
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

    QHeaderView::section {{
        background-color: {theme['sidebar_bg']};
        color: {theme['text']};
        padding: 8px;
        border: none;
        font-weight: 600;
    }}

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
    
    QToolButton {{
        background-color: {theme['sidebar_bg']};
        border-top-left-radius: 6px;
        border-top-right-radius: 6px;
        border-bottom-left-radius: 6px;
        border-bottom-right-radius: 6px;
    }}

    QToolButton:checked {{
        border-top-left-radius: 6px;
        border-top-right-radius: 6px;
        border-bottom-left-radius: 0px;
        border-bottom-right-radius: 0px;
    }}

    QComboBox {{
        border: 1px solid #cccccc;
        border-radius: 6px;
        padding: 4px 8px;
        background-color: white;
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
        image: url(front/assets/icons/down_arrow.png);
        width: 10px;
        height: 10px;
    }}

    QComboBox::down-arrow:on {{
        image: url(front/assets/icons/left_arrow.png);
        width: 10px;
        height: 10px;
    }}

    QTextEdit {{
        background-color: {theme['sidebar_bg']};
        border-radius: 6px;
    }}

    QLineEdit {{
        border-radius: 6px;
    }}

    QDoubleSpinBox {{
        background-color: {theme['accent']};
        color: {theme['warning_text']};
    }}

    CollapsibleSection {{
        background-color: {theme['sidebar_bg']};
    }}

    QCalendarWidget QToolButton {{
        background-color: transparent;
        color: #4B6A88;
    }}

    QCalendarWidget QAbstractItemView:enabled {{
        selection-background-color: #8FA7BB;
        selection-color: #FAFBFB;
    }}

    QCalendarWidget QWidget#qt_calendar_navigationbar {{
        background-color: #D4CEC0;
    }}

    QCalendarWidget QWidget {{
        background-color: {theme['surface']};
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

    QCalendarWidget QWidget#qt_calendar_navigationbar {{
        background-color: {theme['sidebar_bg']};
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
            background-color: {theme['sidebar_bg']};
            color: {theme['warning_text']};
        }}
    """