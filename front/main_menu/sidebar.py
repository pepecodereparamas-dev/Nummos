from PySide6.QtWidgets import QScrollArea, QWidget, QVBoxLayout, QLabel, QPushButton
from PySide6.QtCore import Qt
from front.main_menu.collapsible_section import CollapsibleSection
from front.contact_box import ContactBox
from front.assets.texts import SIDEBAR_MENU, CONTACT_US, INSTRUCTIONS
from src.router import Router, Message



class Sidebar(QScrollArea):

    def __init__(self):
        super().__init__()
        self.router = Router()
        self.setWidgetResizable(True)
        self.setMinimumWidth(280)
        self.setMaximumWidth(380)
        self.sections = []

        container = QWidget()
        container.setObjectName("sidebarContainer")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(10, 10, 10, 10)
        layout.setSpacing(2)
 
        title = QLabel("Menú Principal")
        title.setObjectName("title")
        title.setAlignment(Qt.AlignCenter)

        layout.addWidget(title)
        layout.addSpacing(10)

        for section_name, items in SIDEBAR_MENU.items():
            section = CollapsibleSection(section_name)
 
            for item_name in items:
                btn = QPushButton(item_name)
                btn.setObjectName("secondary")

                key = f"{section_name}::{item_name}"
                btn.clicked.connect(lambda checked=False, k=key: self._on_click(k))

                section.add_widget(btn)
 
            section.expanded.connect(self._collapse_others)
            self.sections.append(section)
            layout.addWidget(section)

        layout.addStretch()

        contact_layout = QVBoxLayout()
        contact_layout.setContentsMargins(2, 2, 2, 2)
        contact_layout.setSpacing(4)

        contact_title = QLabel("Contáctanos")
        contact_title.setObjectName("contact")
        contact_title.setAlignment(Qt.AlignCenter)

        contact_layout.addWidget(contact_title)
 
        for icon, text in CONTACT_US.items():
            contact_box = ContactBox(icon, text)
            contact_layout.addWidget(contact_box)

        layout.addLayout(contact_layout)
        
        self.setWidget(container)

 
    def _collapse_others(self, opened_section: CollapsibleSection):

        for section in self.sections:
            if section is not opened_section:
                section.collapse()


    def _on_click(self, key):
        instruction = INSTRUCTIONS.get(key)

        if instruction:
            self.router.handle(Message(instruction=instruction, data=key))

        else:
            self.router.raise_error_box(Message(instruction="error", data=f"No existe el la función: {key}."))