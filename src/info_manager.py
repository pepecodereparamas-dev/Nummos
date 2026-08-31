from database.models import (
    MyCompany, Client, User, Invoice, Product
    )
from PySide6.QtCore import Slot
from validation.tools import capitalize_dict
from src.router import Router, Message
from src.errors import DatabaseError
from src.crud import create, read_one, read_all, update, delete


class InfoManager():
    def __init__(self):
        self.router = Router()
        self.router.client_to_db.connect(self.client_to_db)

        self.sqalchemy_models = [
            MyCompany, Client, User, Invoice, Product
        ]


    @Slot(dict)
    def client_to_db(self, data: dict):
        data = capitalize_dict(data)

        try:
            create(data, Client)
            print(data)
            self.router.handle(Message("ok", f"Cliente {data.get('name')} creado con éxito."))

        except DatabaseError as e:
            self.router.handle(Message("error", str(e)))


info = InfoManager()