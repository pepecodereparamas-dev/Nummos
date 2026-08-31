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
    
    QWidget#collapsible {{
        background-color: {theme['background']};
        border-top-left-radius: 0px;
        border-top-right-radius: 0px;
        border-bottom-left-radius: 6px;
        border-bottom-right-radius: 6px;;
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
        border-radius: 12px;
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

    QLabel#tableTitle {{
        font-size: 15px;
        font-weight: 600;
        border-radius: 10px;
        color: {theme['text']};
        padding: 4px 8px;
    }}

    QTableWidget#dataTable {{
        background-color: {theme['surface']};
        border: 1px solid {theme['border']};
        border-radius: 10px;
        gridline-color: {theme['border']};
        font-size: 13px;
    }}

    QTableWidget#dataTable::item {{
        padding: 6px 8px;
        border-radius: 6px;
    }}

    QTableWidget#dataTable::item:selected {{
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
        border-bottom-left-radius: 0px;
        border-bottom-right-radius: 0px;
    }}
        
    CollapsibleSection {{
        background-color: {theme['sidebar_bg']};
    }}
    """