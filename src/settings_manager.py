from PySide6.QtCore import QObject, Signal, QSettings, QStandardPaths
from pathlib import Path

_SETTINGS_ORG = "Nummos"
_SETTINGS_APP = "Nummos"

_DEFAULTS = {
    "invoice/default_iva_percent": 21,
    "invoice/default_discount_percent": 0,
    "invoice/default_due_date_days": 30,
    "general/confirm_before_delete": True,
}


class SettingsManager(QObject):

    settings_changed = Signal(str)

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

    def _get(self, key: str):
        default = _DEFAULTS[key]
        value = self._settings.value(key, default)

        if isinstance(default, bool):
            if isinstance(value, str):
                return value.lower() in ("true", "1")
            return bool(value)

        if isinstance(default, int):
            return int(value)

        return value

    def _set(self, key: str, value):
        self._settings.setValue(key, value)
        self.settings_changed.emit(key)


    @property
    def default_iva_percent(self) -> int:
        return self._get("invoice/default_iva_percent")


    @default_iva_percent.setter
    def default_iva_percent(self, value: int):
        self._set("invoice/default_iva_percent", value)


    @property
    def default_discount_percent(self) -> int:
        return self._get("invoice/default_discount_percent")


    @default_discount_percent.setter
    def default_discount_percent(self, value: int):
        self._set("invoice/default_discount_percent", value)


    @property
    def default_due_date_days(self) -> int:
        return self._get("invoice/default_due_date_days")


    @default_due_date_days.setter
    def default_due_date_days(self, value: int):
        self._set("invoice/default_due_date_days", value)


    @property
    def confirm_before_delete(self) -> bool:
        return self._get("general/confirm_before_delete")


    @confirm_before_delete.setter
    def confirm_before_delete(self, value: bool):
        self._set("general/confirm_before_delete", value)


    def _default_invoices_dir(self) -> str:
        documents = QStandardPaths.writableLocation(
            QStandardPaths.StandardLocation.DocumentsLocation
        )
        return str(Path(documents) / "Nummos" / "Facturas")

    @property
    def invoices_dir(self) -> str:
        path_str = self._settings.value("invoice/output_dir", self._default_invoices_dir())
        path = Path(path_str)
        path.mkdir(parents=True, exist_ok=True)  # se autorrepara si el usuario borró la carpeta
        return path

    @invoices_dir.setter
    def invoices_dir(self, value: str):
        Path(value).mkdir(parents=True, exist_ok=True)
        self._set("invoice/output_dir", value)
