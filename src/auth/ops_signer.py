from dataclasses import dataclass
from datetime import datetime, timezone, date
from enum import Enum
from pydantic import ValidationError
from front.assets.texts import SQLITE_MODEL, PYDANTIC_SCHEMA
from PySide6.QtCore import QObject
from src.router import Router, Message
from validation.schemas_in import OperationIN
from src.auth.log_session import Session
from database.models import Job, Invoice, MyCompany
from src.crud import read_all
from src.errors import DatabaseError
from validation.tools import validation_error_report

class ActionType(str, Enum):
    CREATE = "crea"
    UPDATE = "actualiza"
    DELETE = "elimina"


def _json_safe(value):
    if isinstance(value, (datetime, date)):
        return value.isoformat()

    if isinstance(value, Enum):
        return value.value

    return value


def _sanitize_changes(changes: dict | None) -> dict | None:
    if changes is None:
        return None

    return {k: _json_safe(v) for k, v in changes.items()}



@dataclass
class SignedOperation:
    entity_type: str
    entity_id: int
    action: ActionType
    summary: str
    changes: dict|None = None

    def to_dict(self) -> dict:
        return {
            "entity_type": self.entity_type,
            "action": self.action,
            "summary": self.summary,
            "changes": self.changes,
        }


class OperationSigner(QObject):

    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance


    def __init__(self):
        if not getattr(self, "_initialized", False):
            self._initialized = True
            super().__init__()

            self.router = Router()

    
    def get_user(self) -> str:
        try:
            companies = read_all(MyCompany)

        except DatabaseError:
            return "Sistema"

        return companies[0].name if companies else "Sistema"


    '''def get_user(self) -> tuple[int | None, str]:
        user = Session().get_user()
        if user:
            return (user.get('id'), user.get('name'))

        return (None, "Sistema")'''


    def get_now(self) -> datetime:
        return datetime.now(timezone.utc)

        
    def get_ops_sign(self, model: SQLITE_MODEL, schema: PYDANTIC_SCHEMA, action: ActionType, changes: dict|None = None) -> dict|None:
        signer = OperationSigner()
        now = signer.get_now()
        user_name = signer.get_user()

        description = SignedOperation(
            entity_type=model.__class__.__name__,
            entity_id=model.id,
            action=action.name,
            summary=f"Usuario {user_name} {action.value} -->> {self._summary_name(model)}'; id: {model.id}; time: {now.strftime('%Y-%m-%d %H:%M:%S')}",
            changes=_sanitize_changes(changes)
        )

        raw_data = {
            "date": now,
            "description": description.to_dict()
        }

        try:
            data: PYDANTIC_SCHEMA = schema(**raw_data)

        except ValidationError as ve:
            print(validation_error_report(ve))
            return None

        return data.model_dump()


    @staticmethod
    def _summary_name(model):
        match model:
            case Invoice():
                return model.invoice_number

            case _:
                try:
                    return model.name

                except AttributeError:
                    return model.__class__.__name__

