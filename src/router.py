from dataclasses import dataclass
from PySide6.QtCore import QObject, Signal, Slot
from front.assets.texts import SQLITE_MODEL


@dataclass
class Message():
    instruction: str
    data: str|dict|None = None
    model: SQLITE_MODEL|None = None


class Router(QObject):

    close_request = Signal(str)
    open_page = Signal(str)

    #Generic signals
    ok = Signal(str, str)
    error = Signal(str, str)

    # Success
    created = Signal(str)
    updated = Signal(int, object)
    deleted = Signal(int)

    #Main
    create = Signal(dict, object)
    load = Signal(object)
    search = Signal(str, object)
    update = Signal(dict, object)
    delete = Signal(int, object)
    details = Signal(dict, object)

    #Log
    login = Signal(dict, object)
    register_user = Signal(dict, object)
    login_ok = Signal(dict)

    #Others
    items_loaded = Signal(list, type)
    my_company_check = Signal(str)
    selected = Signal(dict, object)
 
    
    _instance = None

    # (data, model) -> emit(data, model)
    _DATA_MODEL_SIGNALS = (
        "create", "search", "update", "delete", "items_loaded", 
        "details", "selected", "updated", "login", "register_user"
        )
    # (model) -> emit(model)
    _MODEL_ONLY_SIGNALS = ("load",)
    # (instruction, data) -> emit(instruction, data)
    _INSTRUCTION_DATA_SIGNALS = ("ok", "error")
    # (data) -> emit(data or None)
    _SINGLE_ARG_SIGNALS = ("created", "deleted", "open_page", "login_ok")

    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance


    def __init__(self):
        if not hasattr(self, "_instructions"):
            super().__init__()

            self._instructions = {
                inst for inst, value in type(self).__dict__.items()
                if isinstance(value, Signal)
            }


    @Slot(Message)
    def handle(self, message: Message):
        instruction = message.instruction

        if instruction not in self._instructions:
            raise ValueError(f"Instruction '{instruction}' is not a valid instruction.")

        signal = getattr(self, instruction)

        match instruction:
            case i if i in self._MODEL_ONLY_SIGNALS:
                signal.emit(message.model)

            case i if i in self._DATA_MODEL_SIGNALS:
                signal.emit(message.data, message.model)

            case i if i in self._INSTRUCTION_DATA_SIGNALS:
                signal.emit(message.instruction, message.data or None)

            case _:
                signal.emit(message.data or None)


    @Slot(Message)
    def raise_error_box(self, message: Message):
        self.error.emit(message.instruction, message.data or "Error desconocido. Inténtalo más tarde.")


    @Slot(Message)
    def raise_ok_box(self, message: Message):
        self.ok.emit(message.instruction, message.data or "Operación completada con éxito.")