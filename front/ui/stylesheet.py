def build_stylesheet(theme: dict) -> str:
    return f"""
    QWidget {{
        background-color: {theme['background']};
        color: {theme['text']};
    }}

    QWidget#sidebar_container {{
        background-color: {theme['sidebar_bg']};
        color: {theme['text']};
    }}

    QLabel#title {{
        background-color: {theme['sidebar_bg']};
        font-size: 28px;
        font-weight: 600;
        color: {theme['text']};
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

    CollapsibleSection {{
        background-color: {theme['sidebar_bg']};
        border-radius: 10px;
    }}
    """