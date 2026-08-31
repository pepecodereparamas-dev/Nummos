from dataclasses import dataclass
from PySide6.QtCore import QObject, Signal, Slot


@dataclass
class Message():
    instruction: str
    data: str|dict|None = None


class Router(QObject):
    #Generic signals
    ok = Signal(str, str)
    error = Signal(str, str)
    #Create cliente protocol
    create_client = Signal(str)
    client_to_db = Signal(dict)
    #View client protocol

    _instance = None
    _GENERIC_SIGNALS = {"ok", "error"}


    def __new__(cls, *args, **kwargs):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self):
        if not hasattr(self, "_instructions"):
            super().__init__()
            self._instructions = {
                name for name, value in type(self).__dict__.items()
                if isinstance(value, Signal)
            }


    @Slot(Message)
    def handle(self, message: Message):
        instruction = message.instruction

        if instruction not in self._instructions:
            raise ValueError(f"Instruction '{instruction}' is not a valid instruction.")

        signal = getattr(self, instruction)

        if instruction in self._GENERIC_SIGNALS:
            signal.emit(message.instruction, message.data)

        else:
            signal.emit(message.data)


    @Slot(Message)
    def raise_error_box(self, message: Message):
        self.error.emit(message.instruction, message.data or "Error desconocido. Inténtalo más tarde.")
        self.ok.emit(message.instruction, message.data or "Operación completada con éxito.")