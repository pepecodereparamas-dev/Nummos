from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QScrollArea, QFrame
)
from PySide6.QtGui import QIcon
from PySide6.QtCore import Qt
from front.assets.paths import resource_path
from front.ui.theme_manager import ThemeManager
from front.ui.themes import THEMES

APP_VERSION = "1.0.0"


def _build_about_html(roles: dict) -> str:
    text = roles["text"]
    muted = roles["text_muted"]
    accent = roles["accent"]

    return f"""
    <div style="color:{text};">

        <p style="font-size:13px; line-height:150%; text-align:justify; margin-bottom:18px;">
            <b>Nummos</b> es el programa de gestión interna para llevar el control
            de clientes, trabajos, albaranes y facturas de la empresa, de principio
            a fin, desde un mismo sitio.
        </p>

        <h3 style="font-size:15px; color:{accent}; margin-bottom:6px;">
            📁 Secciones principales
        </h3>
        <p style="font-size:13px; line-height:150%; margin-bottom:18px;">
            <b>Mi Empresa</b> — tus datos fiscales y logo, los que salen en las facturas.<br>
            <b>Clientes</b> — la ficha de cada cliente (nombre, dirección, NIF, contacto).<br>
            <b>Trabajos</b> — los trabajos realizados o pendientes, asociados a un cliente.<br>
            <b>Productos</b> — el catálogo de conceptos y precios que se usan al facturar.<br>
            <b>Albaranes</b> — el registro de lo entregado o trabajado, antes de facturar.<br>
            <b>Facturas</b> — el documento final, generado a partir de uno o varios albaranes.<br>
            <b>Usuarios</b> — quién tiene acceso al programa.<br>
            <b>Ajustes</b> — IVA por defecto, carpeta de guardado, tema visual, etc.
        </p>

        <h3 style="font-size:15px; color:{accent}; margin-bottom:6px;">
            🧾 Los 4 estados de una factura
        </h3>
        <p style="font-size:13px; line-height:150%; margin-bottom:18px;">
            <b>Albarán</b> — estado inicial. Es un trabajo o entrega registrada, todavía
            sin convertir en factura.<br>
            <b>Pendiente</b> — ya es una factura formal (tras agrupar uno o varios
            albaranes), esperando el cobro.<br>
            <b>Pagada</b> — el cliente ya ha pagado.<br>
            <b>Impagada</b> — venció el plazo y sigue sin cobrarse.
        </p>

        <h3 style="font-size:15px; color:{accent}; margin-bottom:6px;">
            👤 Cómo dar de alta un cliente nuevo
        </h3>
        <p style="font-size:13px; line-height:150%; margin-bottom:18px;">
            1. Ve al menú <b>Clientes → Nuevo cliente</b>.<br>
            2. Rellena sus datos (nombre, dirección, NIF, contacto).<br>
            3. Pulsa <b>Crear</b>. Ya puedes asignarle trabajos, albaranes y facturas.
        </p>

        <h3 style="font-size:15px; color:{accent}; margin-bottom:6px;">
            💶 Cómo emitir una factura, paso a paso
        </h3>
        <p style="font-size:13px; line-height:150%; margin-bottom:18px;">
            1. Asegúrate de tener rellenados los datos de <b>Mi Empresa</b> — sin
            eso, no se puede generar ninguna factura.<br>
            2. Ve creando <b>Albaranes → Nuevo albarán</b> para ese cliente, uno por
            cada entrega o trabajo realizado.<br>
            3. Cuando quieras facturar, entra en <b>Albaranes → Agrupar albaranes</b>,
            selecciona el cliente y marca los albaranes que quieres incluir.<br>
            4. Al agruparlos se genera la factura, visible en
            <b>Facturas → Ver facturas</b>.<br>
            5. Desde ahí puedes <b>guardarla como PDF</b>, <b>imprimirla</b> o
            <b>enviarla por email</b> directamente.
        </p>

        <h3 style="font-size:15px; color:{accent}; margin-bottom:6px;">
            🛠️ Otras utilidades
        </h3>
        <p style="font-size:13px; line-height:150%; margin-bottom:4px;">
            <b>Buscar</b> — localiza cualquier cliente, factura o trabajo desde la
            barra superior.<br>
            <b>Resumen del mes</b> — resumen rápido de la actividad del mes en curso.<br>
            <b>Ajustes → Preferencias</b> — IVA por defecto, descuento, días de
            vencimiento y carpeta donde se guardan las facturas.<br>
            <b>Tema visual</b> — claro, oscuro o grafito, a tu gusto.
        </p>

        <hr style="border: none; border-top: 1px solid {muted}; margin: 16px 0 10px 0;">

        <p style="font-size:11px; color:{muted}; text-align:center;">
            Nummos · versión {APP_VERSION}<br>
            Software de gestión interna desarrollado a medida.
        </p>

    </div>
    """


class AboutDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("aboutDialog")
        self.setWindowTitle("Acerca de Nummos")
        self.setMinimumSize(480, 560)
        self.setMaximumSize(560, 700)

        roles = THEMES[ThemeManager().current]

        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(20, 20, 20, 16)
        root_layout.setSpacing(12)

        header_layout = QHBoxLayout()
        header_layout.setSpacing(12)

        icon_label = QLabel()
        app_icon = QIcon(resource_path("front/assets/icons/nummos_icon.ico"))
        icon_label.setPixmap(app_icon.pixmap(48, 48))
        icon_label.setFixedSize(48, 48)

        title_layout = QVBoxLayout()
        title_layout.setSpacing(0)

        title_label = QLabel("Nummos")
        title_label.setStyleSheet(f"font-size:22px; font-weight:700; color:{roles['text']};")

        subtitle_label = QLabel("Gestión de clientes, albaranes y facturas")
        subtitle_label.setStyleSheet(f"font-size:12px; color:{roles['text_muted']};")

        title_layout.addWidget(title_label)
        title_layout.addWidget(subtitle_label)

        header_layout.addWidget(icon_label)
        header_layout.addLayout(title_layout)
        header_layout.addStretch()

        root_layout.addLayout(header_layout)

        divider = QFrame()
        divider.setFrameShape(QFrame.HLine)
        divider.setStyleSheet(f"color:{roles['border']};")
        root_layout.addWidget(divider)

        content_label = QLabel()
        content_label.setTextFormat(Qt.RichText)
        content_label.setWordWrap(True)
        content_label.setText(_build_about_html(roles))
        content_label.setAlignment(Qt.AlignTop)

        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setFrameShape(QFrame.NoFrame)
        scroll_area.setWidget(content_label)

        root_layout.addWidget(scroll_area, 1)

        close_button = QPushButton("Cerrar")
        close_button.setFixedWidth(100)
        close_button.clicked.connect(self.accept)

        button_row = QHBoxLayout()
        button_row.addStretch()
        button_row.addWidget(close_button)

        root_layout.addLayout(button_row)