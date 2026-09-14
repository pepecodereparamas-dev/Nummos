from database.models import (
    MyCompany, Client, User, Invoice, Product
    )
from PySide6.QtCore import Slot
from validation.tools import capitalize_dict, serialize
from src.router import Router, Message
from src.errors import DatabaseError
from src.crud import create, read_one, read_all, update, delete, generic_search
from front.assets.texts import SQLITE_MODEL


class InfoManager():
    def __init__(self):
        self.router = Router()

        #Connections
        self._signals = (
            "create", "load", "search", "update", "delete", "my_company_check"
        )
        self._methods = (
                "_create", "_load", "_search", "_update", "_delete", "_my_company_check"
            )

        for signal, method in zip(self._signals, self._methods):
            getattr(self.router, signal).connect(getattr(self, method))


    @Slot(dict, object)
    def _create(self, data: dict, model: SQLITE_MODEL):
        data = capitalize_dict(data)

        try:
            create(data, model)
            self.router.handle(Message("ok", "Creado con éxito."))
            self.router.handle(Message("created", model.__name__
            ))

        except DatabaseError as e:
            self.router.handle(Message("error", str(e)))


    @Slot(object)
    def _load(self, model: SQLITE_MODEL):
        try:
            items = [serialize(item) for item in read_all(model)]
            self.router.handle(Message("items_loaded", items, model))

        except DatabaseError as e:
            self.router.handle(Message("error", str(e)))

    
    @Slot(str, object)
    def _search(self, query: str, model: SQLITE_MODEL):
        try:
            items = [serialize(item) for item in generic_search(model, query)]
            self.router.handle(Message("items_loaded", items, model))

        except DatabaseError as e:
            self.router.handle(Message("error", str(e)))


    @Slot(dict, object)
    def _update(self, data: dict, model: SQLITE_MODEL):
        data = capitalize_dict(data)

        id = data.pop("id")
        fields = list(data.keys())
        values = list(data.values())

        try:
            update(model, id, fields, values)
            self.router.handle(Message("ok", f"Actualizado correctamente."))
            self.router.handle(Message("updated", id, model))

        except DatabaseError as e:
            self.router.handle(Message("error", str(e)))


    @Slot(int, object)
    def _delete(self, id: int, model: SQLITE_MODEL):

        try:
            delete(model, id)
            self.router.handle(Message("ok", "Eliminado correctamente."))
            self.router.handle(Message("deleted", id))

        except DatabaseError as e:
            self.router.handle(Message("error", str(e)))


    @Slot(str)
    def _my_company_check(self, key: str):
        try:
            exists: list = read_all(MyCompany)

            if exists:
                data = serialize(exists[0])
                self.router.handle(Message(instruction="details", data=data, model=MyCompany))

            else:
                self.router.handle(Message("open_page", key))

        except DatabaseError as e:
            self.router.handle(Message("error", str(e)))



info = InfoManager()