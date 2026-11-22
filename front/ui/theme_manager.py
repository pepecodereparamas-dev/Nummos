from PySide6.QtCore import QObject, Signal, QSettings
from PySide6.QtWidgets import QApplication
from front.ui.stylesheet import build_stylesheet
from front.ui.themes import THEMES

_SETTINGS_ORG = "Nummos"
_SETTINGS_APP = "Nummos"
_SETTINGS_KEY = "theme"
_DEFAULT_THEME = "light"


class ThemeManager(QObject):
    theme_changed = Signal(str)

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance


    def __init__(self):
        if not getattr(self, "_initialized", False):
            self._initialized = True
            super().__init__()
            self._settings = QSettings(_SETTINGS_ORG, _SETTINGS_APP)
            self._current = self._settings.value(_SETTINGS_KEY, _DEFAULT_THEME)

            if self._current not in THEMES:
                self._current = _DEFAULT_THEME


    def apply_saved(self):
        roles = THEMES[self._current]
        QApplication.instance().setStyleSheet(build_stylesheet(roles))


    def apply(self, theme_name: str):
        if theme_name not in THEMES:
            return

        self._current = theme_name
        self._settings.setValue(_SETTINGS_KEY, theme_name)

        roles = THEMES[theme_name]
        QApplication.instance().setStyleSheet(build_stylesheet(roles))
        self.theme_changed.emit(theme_name)


    @property
    def current(self) -> str:
        return self._current