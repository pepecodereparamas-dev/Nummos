# front/ui/themes.py

# --------------------------------------------------------------------------- #
# TEMA CLARO 
# --------------------------------------------------------------------------- #

COLORS_LIGHT = {
    "soft_white": '#FAFBFB',
    "beige": '#D4CEC0',
    "soft_gray": '#D8DBDA',
    "form_gray": '#E2E4E3',
    "blue_grey": '#B9C4C7',
    "grey": "#7F878D",
    "soft_blue": "#8FA7BB",
    "medium_blue": '#6989A3',
    "dark_blue": '#5A7890',
    "blue_text": '#4B6A88',
    "soft_red": "#B15B4F",
    "medium_red": "#8A4339",
    "dark_red": "#77291E",
    "ok_green": "#6E8F6B"
}

ROLES_LIGHT = {
    "background": COLORS_LIGHT["soft_gray"],
    "form_background": COLORS_LIGHT["form_gray"],
    "surface": COLORS_LIGHT["soft_white"],
    "border": COLORS_LIGHT["blue_grey"],
    "border_focus": COLORS_LIGHT["soft_blue"],
    "text": COLORS_LIGHT["blue_text"],
    "text_muted": COLORS_LIGHT["grey"],
    "warning_text": COLORS_LIGHT["soft_gray"],
    "accent": COLORS_LIGHT["soft_blue"],
    "accent_hover": COLORS_LIGHT["medium_blue"],
    "accent_pressed": COLORS_LIGHT["dark_blue"],
    "warning": COLORS_LIGHT["soft_red"],
    "warning_hover": COLORS_LIGHT["medium_red"],
    "warning_pressed": COLORS_LIGHT["dark_red"],
    "highlight": COLORS_LIGHT["beige"],
    "sidebar_bg": COLORS_LIGHT["beige"],
    "ok": COLORS_LIGHT["ok_green"]
}


# --------------------------------------------------------------------------- #
# TEMA OSCURO
# --------------------------------------------------------------------------- #

COLORS_DARK = {
    "night_900": "#1B1D21",   # fondo general (el más profundo)
    "night_800": "#222429",   # sidebar
    "night_700": "#2A2D33",   # tarjetas / formularios
    "night_600": "#33363D",   # superficies interactivas (inputs, tablas)
    "night_500": "#3E424A",   # bordes
    "text_hi": "#E7E9ED",     # texto principal
    "text_lo": "#9399A6",     # texto secundario
    "blue_500": "#5B93B8",    # acento
    "blue_600": "#4A7EA1",    # acento, hover (más oscuro)
    "blue_700": "#3A6584",    # acento, presionado (más oscuro aún)
    "red_500": "#C1685B",     # advertencia
    "red_600": "#A8574B",     # advertencia, hover
    "red_700": "#8A473D",     # advertencia, presionado
    "near_white": "#F5F7FA",
    "ok_green": "#6E8F6B"
}

ROLES_DARK = {
    "background": COLORS_DARK["night_900"],
    "form_background": COLORS_DARK["night_700"],
    "surface": COLORS_DARK["night_600"],
    "border": COLORS_DARK["night_500"],
    "border_focus": COLORS_DARK["blue_500"],
    "text": COLORS_DARK["text_hi"],
    "text_muted": COLORS_DARK["text_lo"],
    "warning_text": COLORS_DARK["near_white"],
    "accent": COLORS_DARK["blue_500"],
    "accent_hover": COLORS_DARK["blue_600"],
    "accent_pressed": COLORS_DARK["blue_700"],
    "warning": COLORS_DARK["red_500"],
    "warning_hover": COLORS_DARK["red_600"],
    "warning_pressed": COLORS_DARK["red_700"],
    "highlight": COLORS_DARK["night_500"],
    "sidebar_bg": COLORS_DARK["night_800"],
    "ok": COLORS_LIGHT["ok_green"]
}


# --------------------------------------------------------------------------- #
# TEMA GRAFITO 
# --------------------------------------------------------------------------- #

COLORS_GRAPHITE = {
    "white": "#FFFFFF",
    "gray_50": "#F7F8FA",
    "gray_100": "#EEF0F3",
    "gray_200": "#E2E5EA",
    "gray_300": "#CBD0D8",
    "gray_500": "#6B7280",
    "gray_800": "#1F2430",
    "indigo_500": "#5B6EF5",
    "indigo_600": "#4C5BE0",
    "indigo_700": "#3A46B8",
    "red_500": "#E15347",
    "red_600": "#C23F35",
    "red_700": "#9E2F26",
    "ok_green": "#6E8F6B"
}

ROLES_GRAPHITE = {
    "background": COLORS_GRAPHITE["gray_100"],
    "form_background": COLORS_GRAPHITE["gray_50"],
    "surface": COLORS_GRAPHITE["white"],
    "border": COLORS_GRAPHITE["gray_300"],
    "border_focus": COLORS_GRAPHITE["indigo_500"],
    "text": COLORS_GRAPHITE["gray_800"],
    "text_muted": COLORS_GRAPHITE["gray_500"],
    "warning_text": COLORS_GRAPHITE["white"],
    "accent": COLORS_GRAPHITE["indigo_500"],
    "accent_hover": COLORS_GRAPHITE["indigo_600"],
    "accent_pressed": COLORS_GRAPHITE["indigo_700"],
    "warning": COLORS_GRAPHITE["red_500"],
    "warning_hover": COLORS_GRAPHITE["red_600"],
    "warning_pressed": COLORS_GRAPHITE["red_700"],
    "highlight": COLORS_GRAPHITE["gray_200"],
    "sidebar_bg": COLORS_GRAPHITE["gray_200"],
    "ok": COLORS_LIGHT["ok_green"]
}


# --------------------------------------------------------------------------- #
# Registro central de temas
# --------------------------------------------------------------------------- #

THEMES = {
    "light": ROLES_LIGHT,
    "dark": ROLES_DARK,
    "graphite": ROLES_GRAPHITE,
}

THEME_LABELS = {
    "light": "Claro",
    "dark": "Oscuro",
    "graphite": "Grafito",
}

ROLES = ROLES_LIGHT
COLORS = COLORS_LIGHT