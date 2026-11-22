from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QScrollArea,
    QLabel, QComboBox, QSpinBox, QCheckBox, QFrame,
    QLineEdit, QPushButton, QFileDialog
)
from front.ui.theme_manager import ThemeManager
from front.ui.themes import THEME_LABELS
from src.settings_manager import SettingsManager


class PreferencesPage(QWidget):

    def __init__(self):
        super().__init__()

        self.theme_manager = ThemeManager()
        self.settings = SettingsManager()

        self.root_layout = QVBoxLayout(self)
        self.root_layout.setContentsMargins(24, 20, 24, 20)
        self.root_layout.setSpacing(16)

        self.card = QWidget()
        self.card.setObjectName("formCard")
        self.card_layout = QVBoxLayout(self.card)
        self.card_layout.setContentsMargins(24, 24, 24, 24)
        self.card_layout.setSpacing(24)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setWidget(self.card)

        self.root_layout.addWidget(scroll)

        self._build_content()


    def _build_content(self):
        self._build_appearance_section()
        self._build_divider()
        self._build_invoicing_section()
        self._build_divider()
        self._build_general_section()
        self.card_layout.addStretch()


    def _build_divider(self):
        line = QFrame()
        line.setFrameShape(QFrame.Shape.HLine)
        line.setObjectName("hint")
        line.setFixedHeight(1)
        self.card_layout.addWidget(line)


    def _section_title(self, text: str) -> QLabel:
        label = QLabel(text)
        label.setObjectName("tableTitle")
        return label


    def _setting_row(self, label_text: str, widget: QWidget) -> QHBoxLayout:
        row = QHBoxLayout()
        row.setContentsMargins(0, 0, 0, 0)
        row.addWidget(QLabel(label_text))
        row.addStretch()
        row.addWidget(widget)
        return row


    def _build_appearance_section(self):
        self.theme_combo = QComboBox()
        self.theme_combo.setFixedWidth(180)

        for theme_key, label in THEME_LABELS.items():
            self.theme_combo.addItem(label, theme_key)

        current_index = self.theme_combo.findData(self.theme_manager.current)
        if current_index >= 0:
            self.theme_combo.setCurrentIndex(current_index)

        self.theme_combo.currentIndexChanged.connect(self._on_theme_selected)

        self.card_layout.addWidget(self._section_title("Apariencia"))
        self.card_layout.addLayout(
            self._setting_row("Tema de la aplicación", self.theme_combo)
        )


    def _on_theme_selected(self, index: int):
        theme_key = self.theme_combo.itemData(index)
        self.theme_manager.apply(theme_key)


    def _build_invoicing_section(self):
        self.iva_spin = QSpinBox()
        self.iva_spin.setRange(0, 100)
        self.iva_spin.setSuffix(" %")
        self.iva_spin.setFixedWidth(90)
        self.iva_spin.setValue(self.settings.default_iva_percent)
        self.iva_spin.valueChanged.connect(self._on_iva_changed)

        self.discount_spin = QSpinBox()
        self.discount_spin.setRange(0, 100)
        self.discount_spin.setSuffix(" %")
        self.discount_spin.setFixedWidth(90)
        self.discount_spin.setValue(self.settings.default_discount_percent)
        self.discount_spin.valueChanged.connect(self._on_discount_changed)

        self.card_layout.addWidget(self._section_title("Facturación"))
        self.card_layout.addLayout(
            self._setting_row("I.V.A. por defecto", self.iva_spin)
        )
        self.card_layout.addLayout(
            self._setting_row("Descuento por defecto", self.discount_spin)
        )

        hint = QLabel(
            "Estos valores se usarán como punto de partida al crear una "
            "nueva factura. Siempre podrás cambiarlos en cada documento."
        )
        hint.setObjectName("hint")
        hint.setWordWrap(True)
        self.card_layout.addWidget(hint)


    def _on_iva_changed(self, value: int):
        self.settings.default_iva_percent = value


    def _on_discount_changed(self, value: int):
        self.settings.default_discount_percent = value


    def _build_general_section(self):
        self.confirm_delete_check = QCheckBox()
        self.confirm_delete_check.setChecked(self.settings.confirm_before_delete)
        self.confirm_delete_check.toggled.connect(self._on_confirm_delete_toggled)

        self.invoices_dir_input = QLineEdit()
        self.invoices_dir_input.setReadOnly(True)
        self.invoices_dir_input.setText(str(self.settings.invoices_dir))

        self.invoices_dir_btn = QPushButton("Examinar...")
        self.invoices_dir_btn.clicked.connect(self._on_select_invoices_dir)

        dir_row = QHBoxLayout()
        dir_row.setContentsMargins(0, 0, 0, 0)
        dir_row.addWidget(self.invoices_dir_input)
        dir_row.addWidget(self.invoices_dir_btn)

        dir_container = QWidget()
        dir_container.setObjectName("spacer")
        dir_container.setLayout(dir_row)

        self.card_layout.addWidget(self._section_title("General"))
        self.card_layout.addLayout(
            self._setting_row("Pedir confirmación antes de eliminar", self.confirm_delete_check)
        )
        self.card_layout.addLayout(
            self._setting_row("Carpeta de facturas PDF", dir_container)
        )


    def _on_select_invoices_dir(self):
        folder = QFileDialog.getExistingDirectory(self, "Seleccionar carpeta de facturas", self.invoices_dir_input.text())

        if folder:
            self.settings.invoices_dir = folder
            self.invoices_dir_input.setText(folder)


    def _on_confirm_delete_toggled(self, checked: bool):
        self.settings.confirm_before_delete = checked