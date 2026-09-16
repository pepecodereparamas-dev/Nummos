from PySide6.QtCore import QObject, Slot
from database.models import User
from src.crud import read_one
from src.router import Router, Message


class Session(QObject):
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)

        return cls._instance


    def __init__(self):
        if not hasattr(self, "_initialized"):

            super().__init__()
            self._initialized = True

            self._logged_user: dict | None = None
            self.router = Router()
            self.router.updated.connect(self._on_updated)
            

    def login(self, user_data: dict):
        self._logged_user = user_data


    def logout(self):
        self._logged_user = None
        self.router.handle(Message("logout"))


    def get_user(self) -> dict | None:
        return self._logged_user


    def is_logged_in(self) -> bool:
        return self._logged_user is not None


    @Slot(int, object)
    def _on_updated(self, updated_id: int, model: type):
        if self._logged_user:

            if model is User and updated_id == self._logged_user["id"]:
                fresh = read_one(User, updated_id)
                self._logged_user = {
                    "id": fresh.id,
                    "name": fresh.name,
                    "email": fresh.email,
                }

