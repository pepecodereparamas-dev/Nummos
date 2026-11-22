from database.models import (
    Client, User, Product, MyCompany, 
    Invoice, Job, Operation)

from validation.schemas_out import (
    ClientOUT, UserOUT, ProductOUT, MyCompanyOUT, 
    InvoiceOUT, JobOUT, OperationOUT
    )
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.exc import (
    IntegrityError, DataError, OperationalError, SQLAlchemyError
)
from typing import TypeVar
from pydantic import BaseModel
from front.assets.paths import resource_path




WELCOME_TEXT = """
<div style="text-align:center;">
    <p style="font-size:17px; font-weight:600; font-style:italic;
              color:#4B6A88; margin-bottom:100px;">
        Compromiso, solidez y precisión en cada movimiento de tierras.
    </p>
    <p style="font-size:14px; line-height:150%; text-align:justify;
              color:#4B6A88; margin-bottom:50px;">
        Desde nuestra fundación, nos hemos consolidado como un referente
        de seriedad y confianza en el sector de las excavaciones. Guiados
        por la responsabilidad y el rigor técnico, transformamos el terreno
        con la máxima seguridad y eficiencia, garantizando el cumplimiento
        estricto de los plazos y normativas en cada proyecto.
    </p>
    <p style="font-size:14px; line-height:150%; text-align:justify;
              color:#4B6A88;">
        Nuestra experiencia, unida a un equipo profesional altamente
        cualificado y una flota técnica avanzada, nos permite ofrecer
        soluciones robustas y adaptadas a las exigencias de nuestros
        clientes. En <b>ExampleCustomer</b>, la profesionalidad y la
        palabra dada son los cimientos de nuestra reputación.
    </p>
</div>
"""


FIELDS_ES = {
    "name": "Nombre", 
    "street": "Calle", 
    "number": "Número",
    "invoice_number": "Nº Factura",
    "floor": "Piso", 
    "door": "Puerta", 
    "city": "Población",
    "postal_code": "C.P.", 
    "community": "Comunidad Autónoma",
    "phone_number": "Teléfono", 
    "email": "Email", 
    "nif": "N.I.F.",
    "notes": "Notas",
    "logo_dir": "Directorio del logo",
    "iban": "Iban",
    "hashed_password": "Contraseña",
    "price": "Precio",
    "description": "Descripción",
    "quantity": "Cantidad",
    "status": "Estado",
    "budget": "Presupuesto",
    "done": "Completado",
    "date": "Fecha",
    "due_date": "Vencimiento",
    "client": "Cliente",
    "client_id": "Cliente",
    "total": "Total",
    "subtotal": "Subtotal",
    "discount": "Descuento",
    "iva": "I.V.A",
    "items": "Productos"
}



SIDEBAR_MENU = {
    "Mi Empresa": [
        "Mis datos",
        "Historial de operaciones"
    ],
    "Albaranes": [
        "Nuevo albarán",
        "Ver albaranes",
        "Agrupar albaranes"
    ],
    "Facturas": [
        "Ver facturas"
    ],
    "Clientes": [
        "Nuevo cliente", 
        "Ver clientes"
    ],
    "Productos": [
        "Nuevo producto", 
        "Ver productos"
    ],
    #"Usuarios": [
        #"Nuevo usuario",
        #"Ver usuarios",
        #"Mi usuario"
    #],
    "Trabajos": [
        "Nuevo trabajo",
        "Ver trabajos"
    ],
    "Ajustes": [
        "Preferencias"
    ]
    
}

INSTRUCTIONS = {
    "Mi Empresa::Mis datos": "my_company_check",
    "Mi Empresa::Historial de operaciones": "open_page",
    "Albaranes::Nuevo albarán": "open_page",
    "Albaranes::Ver albaranes": "open_page",
    "Albaranes::Agrupar albaranes": "open_page",
    "Facturas::Ver facturas": "open_page",
    "Clientes::Nuevo cliente": "open_page",
    "Clientes::Ver clientes": "open_page",
    "Productos::Nuevo producto": "open_page",
    "Productos::Ver productos": "open_page",
    "Usuarios::Nuevo usuario": "open_page",
    "Usuarios::Ver usuarios": "open_page",
    "Usuarios::Mi usuario": "open_page",
    "Trabajos::Nuevo trabajo": "open_page",
    "Trabajos::Ver trabajos": "open_page",
    "Ajustes::Preferencias": "open_page"
}

PASSWORD_HINT = """La contraseña debe tener al menos:\n8 caracteres, una mayúscula, una minúscula, un número y un carácter especial."""

DANGER_CONFIRM_DIALOG = {
    "delete_user": """<b>¡Atención!</b> Esta acción es peligrosa e irreversible.<br>
Al eliminar tu usuario perderás todo tipo de acceso al programa.<br>
¿Desea continuar?""",
    "group_albaranes": """<b>¡Atención!</b> Esta acción es irreversible.<br>
Los albaranes seleccionados se combinarán en uno nuevo y los originales se eliminarán permanentemente.<br>
¿Desea continuar?"""
    }


CONTACT_US = {
    resource_path("front/assets/icons/whatsapp_icon.png"): "Tel. (+34) 684 63 44 11",
    resource_path("front/assets/icons/website_icon.png"): "Web. https://www.reparamas.es/",
}


MODEL_TO_SCHEMA = {
    Client: ClientOUT,
    User: UserOUT,
    Product: ProductOUT,
    MyCompany: MyCompanyOUT,
    Invoice: InvoiceOUT,
    Job: JobOUT,
    Operation: OperationOUT
}



SQLITE_ERRORS = (IntegrityError, DataError, OperationalError, SQLAlchemyError)
SQLITE_MODEL = TypeVar("SQLAlchemyModel", bound=DeclarativeBase)
PYDANTIC_SCHEMA = TypeVar("Pydantic", bound=BaseModel)
