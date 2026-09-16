from datetime import datetime, timedelta, timezone
from PySide6.QtCore import Slot
from database.models import User
from src.router import Router, Message
from src.crud import read_one_by_field, update, read_all
from src.errors import DatabaseError
from src.auth.security import hash_pwd, verify

MAX_ATTEMPTS = 3
LOCK_MINUTES = 5


def has_any_user() -> bool:
        try:
            return len(read_all(User)) > 0

        except DatabaseError:
            return False



class AuthManager:
    _instance = None

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)

        return cls._instance


    def __init__(self):
        if not hasattr(self, "_initialized"):
            self._initialized = True

            self.router = Router()

            self._signals = ("login", "register_user")
            self._methods = ("_login", "_register_user")

            for signal, method in zip(self._signals, self._methods):
                getattr(self.router, signal).connect(getattr(self, method))


    @Slot(dict, object)
    def _register_user(self, data: dict, model: type[User]):
        payload = {
            **data,
            "hashed_password": hash_pwd(data.pop("hashed_password")),
            "status": True,
        }

        self.router.handle(Message("create", payload, model))


    def _safe_update(self, model: type[User], user_id: int, fields: list[str], values: list) -> bool:
        try:
            update(model, user_id, fields, values)
            return True

        except DatabaseError as e:
            self.router.handle(Message("error", str(e)))
            return False


    def _check_locked(self, user: User, model: type[User], data: dict, now: datetime) -> bool:
        locked_until = user.locked_until

        if not locked_until:
            return True

        if locked_until.tzinfo is None:
            locked_until = locked_until.replace(tzinfo=timezone.utc)

        if locked_until <= now:
            return self._safe_update(model, user.id, ["failed_attempts", "locked_until"], [0, None])

        rest = (locked_until - now).seconds // 60 + 1
        self.router.handle(Message("error", f"Cuenta bloqueada. Inténtalo en {rest} min."))
        return False



    def _check_status(self, user: User, model: type[User], data: dict, now: datetime) -> bool:
        if not user.status:
            self.router.handle(Message("error", "Cuenta desactivada."))

        return user.status


    def _check_pwd(self, user: User, model: type[User], data: dict, now: datetime) -> bool:
        true_pwd = verify(data["password"], user.hashed_password)

        if not true_pwd:
            attempts = user.failed_attempts + 1
            locked_until = user.locked_until

            if attempts >= MAX_ATTEMPTS:
                locked_until = now + timedelta(minutes=LOCK_MINUTES)
                attempts = 0

            self._safe_update(model, user.id, ["failed_attempts", "locked_until"], [attempts, locked_until])
            self.router.handle(Message("error", "Usuario y/o contraseña incorrectos."))

        else:
            self._safe_update(model, user.id, ["failed_attempts", "locked_until"], [0, None])

        return true_pwd


    @Slot(dict, object)
    def _login(self, data: dict, model: type[User]):
        try:
            user = read_one_by_field("email", model, data["email"])

        except DatabaseError as e:
            self.router.handle(Message("error", str(e)))
            user = None

        if user:
            now = datetime.now(timezone.utc)
            filters = ("_check_locked", "_check_status", "_check_pwd")
            error = False

            for f in filters:
                if not getattr(self, f)(user, model, data, now):
                    error = True
                    break

            if not error:
                self.router.handle(Message("login_ok", {
                    "id": user.id,
                    "name": user.name,
                    "email": user.email,
                }))

        else:
            self.router.handle(Message("error", "Usuario y/o contraseña incorrectos."))