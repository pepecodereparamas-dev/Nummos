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



class PDFError(Exception):
    def __init__(self, error: Exception):
        self.import_error = error
        self.message = self.parse_error()
        super().__init__(self.message)


    def parse_error(self) -> str:
        match self.import_error:

            case PermissionError():
                return "No tienes permisos de escritura en esta carpeta o el archivo ya está abierto en otro programa (como un visor de PDF)."

            case FileNotFoundError():
                return "La ruta especificada no existe. El directorio de destino fue borrado o no es válido."

            case IsADirectoryError():
                return "La ruta indicada apunta a una carpeta, no a un archivo. Falta especificar el nombre y la extensión del archivo."

            case OSError()|IOError():
                return f"Error del sistema operativo al intentar guardar el archivo. Detalle técnico: {self.import_error}"

            case FileExistsError():
                return "El archivo ya existe y está protegido. Ya hay un archivo con ese nombre en la misma ubicación y no se permite la sobrescritura."
            
            case _:
                return f"Error desconocido al generar el documento. Detalle técnico: {self.import_error}"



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
            


class EmailError(Exception):
    def __init__(self, error: Exception):
        self.import_error = error
        self.message = self.parse_error()
        super().__init__(self.message)

    def parse_error(self) -> str:
        match self.import_error:
            case AttributeError():
                return "Error de atributo: Se intentó acceder a un método o propiedad en un objeto nulo o incompatible (como intentar usar .resolve() en un objeto NoneType)."
            
            case TypeError():
                return "Error de tipo: Se proporcionó un tipo de dato incorrecto a una función que esperaba texto u otro formato específico."

            case ValueError():
                return "Error de valor: Un argumento tiene un formato inadecuado o no válido (por ejemplo, al intentar codificar caracteres extraños en la URL)."

            case RuntimeError():
                return "Error de ejecución: Fallo en el entorno de PyQt, como intentar acceder al portapapeles sin una instancia de aplicación activa."

            case KeyError():
                return "Error de clave: No se encontró la clave requerida en los diccionarios de datos del cliente o de la factura (ej. faltaba 'email')."

            case PermissionError():
                return "Error de permisos: El sistema operativo denegó el acceso al archivo PDF o a la ruta del sistema."

            case FileNotFoundError():
                return "Error de archivo no encontrado: La ruta del PDF especificada no existe en el disco."

            case OSError():
                return "Error del sistema operativo: Fallo general de E/S al interactuar con el disco, el portapapeles o el sistema operativo."

            case _:
                return "Error desconocido."