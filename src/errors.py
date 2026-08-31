from sqlalchemy.exc import (
    IntegrityError, DataError, OperationalError, SQLAlchemyError
)

class PageError(Exception):
    def __init__(self, message: str):
        super().__init__(message)



class NotFoundError(Exception):
    def __init__(self, model: type):
        self.model = model
        self.message = f"No se encontró ningún registro de {model.__name__}."
        super().__init__(self.message)



class DatabaseError(Exception):
    def __init__(self, error: Exception):
        self.import_error = error
        self.message = self.parse_error()
        super().__init__(self.message)


    def parse_error(self) -> str:
        match self.import_error:

            case IntegrityError():
                detail = str(self.import_error.orig)
                if "nif" in detail:
                    return "NIF existente en la base de datos."

                elif "email" in detail:
                    return "Email existente en la base de datos."

                return "Este registro entra en conflicto con datos ya existentes."

            case DataError():
                return "Alguno de los datos no tiene el formato o tamaño esperado."

            case OperationalError():
                return "No se pudo acceder a la base de datos. Inténtalo de nuevo."

            case SQLAlchemyError():
                return "Ha ocurrido un error inesperado al guardar."

            case NotFoundError():
                return self.import_error.message

            case _:
                return "Error desconocido."