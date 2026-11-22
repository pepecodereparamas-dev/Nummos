from database.models import MyCompany, Operation, Invoice, InvoiceItem
from PySide6.QtCore import Slot
from sqlalchemy import inspect
from validation.tools import capitalize_dict, serialize
from validation.schemas_in import OperationIN
from src.router import Router, Message
from src.errors import DatabaseError
from src.crud import (
    create, read_one, read_all, update, delete, generic_search, sync_invoice_items
    )
from front.assets.texts import SQLITE_MODEL
from src.auth.ops_signer import OperationSigner, ActionType


class InfoManager():

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)

        return cls._instance
    

    def __init__(self):
        if not getattr(self, "_initialized", False):

            self._initialized = True            
            self.router = Router()

            #Connections
            self._signals = (
                "create", "load", "search", "update", "delete", "my_company_check", "delete_group"
            )
            self._methods = (
                    "_create", "_load", "_search", "_update", "_delete", "_my_company_check", "_delete_group"
                )

            for signal, method in zip(self._signals, self._methods):
                getattr(self.router, signal).connect(getattr(self, method))


    def _try_create(self, data: dict, model: SQLITE_MODEL) -> SQLITE_MODEL | None:
        try:
            return create(data, model)
        
        except DatabaseError as e:
            self.router.handle(Message("error", str(e)))
            return None

        
    @Slot(dict, object)
    def _create(self, data: dict, model: SQLITE_MODEL):
        data = capitalize_dict(data)

        if model is Invoice:
            data["items"] = [InvoiceItem(**item) for item in data["items"]]
        
        created = self._try_create(data, model)

        if created is not None:
            name = created.__class__.__name__
            self.router.handle(Message("ok", "Creado con éxito."))
            self.router.handle(Message("created", name))

            if name != "Operation":
                op = OperationSigner().get_ops_sign(created, OperationIN, ActionType.CREATE)

                if op is not None:
                    self._try_create(op, Operation)
        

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
        items_ok = True

        if model is Invoice and "items" in data:
            items = data.pop("items")

            try:
                sync_invoice_items(data["id"], items)
            except DatabaseError as e:
                self.router.handle(Message("error", str(e)))
                items_ok = False

        if items_ok:
            data = capitalize_dict(data)

            id = data.pop("id")
            fields = list(data.keys())
            values = list(data.values())
            changes = {field: value for field, value in zip(fields, values)}
            updated = None

            try:
                updated = update(model, id, fields, values)
            except DatabaseError as e:
                self.router.handle(Message("error", str(e)))

            if updated is not None:
                self.router.handle(Message("ok", "Actualizado correctamente."))
                self.router.handle(Message("updated", id, model))
                op = OperationSigner().get_ops_sign(updated, OperationIN, ActionType.UPDATE, changes)

                if op is not None:
                    self._try_create(op, Operation)


    @Slot(int, object)
    def _delete_group(self, id: int, model: SQLITE_MODEL):
        self._delete(id, model, group=True)


    @Slot(int, object)
    def _delete(self, id: int, model: SQLITE_MODEL, group: bool = False):
        deleted = None

        try:
            deleted = delete(model, id)

        except DatabaseError as e:
            self.router.handle(Message("error", str(e)))

        if deleted is not None:

            if not group:
                self.router.handle(Message("ok", "Eliminado correctamente."))

            self.router.handle(Message("deleted", id))
            op = OperationSigner().get_ops_sign(deleted, OperationIN, ActionType.DELETE)

            if op is not None:
                self._try_create(op, Operation)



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