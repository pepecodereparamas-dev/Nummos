from PySide6.QtWidgets import QScrollArea, QWidget, QVBoxLayout, QLabel, QPushButton
from PySide6.QtCore import Qt
from PySide6.QtGui import QPixmap
from front.collapsible_section import CollapsibleSection
from front.contact_box import ContactBox



class Sidebar(QScrollArea):
    def __init__(self):
        super().__init__()
        self.setWidgetResizable(True)
        self.setMinimumWidth(280)
        self.setMaximumWidth(380)
        self.sections = []

        self.menu = {
            "Mi Empresa": ["Mis datos", "Logo"],
            "Albaranes": ["Nuevo albarán", "Ver albaranes"],
            "Facturación": ["Nueva factura", "Ver facturas"],
            "Clientes": ["Nuevo cliente", "Ver clientes"],
            "Productos": ["Nuevo producto", "Ver productos"],
            "Ajustes Visuales": ["Tema", "Preferencias"]
        }

        self.contact = {
            "front/assets/icons/whatsapp_icon.png" : "684 63 44 11",
            "front/assets/icons/website_icon.png" : "https://www.reparamas.es/"
        }

        container = QWidget()
        container.setObjectName("sidebar_container")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(2)
 
        title = QLabel("Menú Principal")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)

        layout.addWidget(title)
        layout.addSpacing(10)

        for section_name, items in self.menu.items():
            section = CollapsibleSection(section_name)
 
            for item_name in items:
                btn = QPushButton(item_name)
                btn.setObjectName("secondary")
                section.add_widget(btn)
 
            section.expanded.connect(self._collapse_others)
            self.sections.append(section)
            layout.addWidget(section)

        layout.addStretch()

        contact_title = QLabel("Contáctanos")
        contact_title.setObjectName("subtitle")
        contact_title.setAlignment(Qt.AlignCenter)
        layout.addWidget(contact_title)

        for icon, text in self.contact.items():
                    contact_box = ContactBox(icon, text)
                    layout.addWidget(contact_box)
        
        self.setWidget(container)
 
    def _collapse_others(self, opened_section: CollapsibleSection):
        for section in self.sections:
            if section is not opened_section:
                section.collapse()