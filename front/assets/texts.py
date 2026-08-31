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
    "password": "Contraseña",
    "price": "Precio",
    "description": "Descripción",
    "quantity": "Cantidad"
}


PASSWORD_INSTRUCTIONS = """
La contraseña debe constar de al menos 8 caracteres.
En caso de desear generar una contraseña aleatoria, pulsa en 'Generar'."""


SIDEBAR_MENU = {
    "Mi Empresa": [
        "Mis datos"
    ],
    "Albaranes": [
        "Nuevo albarán",
        "Ver albaranes",
        "Facturar albarán"
    ],
    "Facturación": [
        "Ver facturas",
        "Facturas pendientes"
    ],
    "Clientes": [
        "Nuevo cliente", 
        "Ver clientes"
    ],
    "Productos": [
        "Nuevo producto", 
        "Ver productos"
    ],
    "Usuarios": [
        "Añadir usuario",
        "Ver usuarios",
        "Mi usuario"
    ],
    "Ajustes Visuales": [
        "Tema", 
        "Preferencias"
    ]
}

INSTRUCTIONS = {
    "Mi Empresa::Mis datos": "view_my_data",
    "Albaranes::Nuevo albarán": "create_invoice",
    "Albaranes::Ver albaranes": "view_invoices",
    "Albaranes::Facturar albarán": "invoice_delivery_note",
    "Facturación::Ver facturas": "view_invoices",
    "Facturación::Facturas pendientes": "view_pending_invoices",
    "Clientes::Nuevo cliente": "create_client",
    "Clientes::Ver clientes": "view_clients",
    "Productos::Nuevo producto": "create_product",
    "Productos::Ver productos": "view_products",
    "Usuarios::Añadir usuario": "create_user",
    "Usuarios::Ver usuarios": "view_users",
    "Usuarios::Mi usuario": "view_my_user_data",
    "Ajustes Visuales::Tema": "change_theme",
    "Ajustes Visuales::Preferencias": "change_preferences"
}


CONTACT_US = {
    "front/assets/icons/whatsapp_icon.png" : "684 63 44 11",
    "front/assets/icons/website_icon.png" : "https://www.reparamas.es/"
}