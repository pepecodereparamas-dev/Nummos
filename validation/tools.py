from pydantic import ValidationError
from datetime import date
from front.assets.texts import MODEL_TO_SCHEMA, SQLITE_MODEL, PYDANTIC_SCHEMA


def clear_data(data: dict) -> dict:
    result = {}

    for k, v in data.items():
        if v is None or v == "":
            result[k] = None

        elif isinstance(v, str):
            result[k] = v.strip()

        else:
            result[k] = v

    return result


def validation_error_report(error: ValidationError) -> dict:
    print(error)
    return [
        {k: (
            v if type(v) != tuple else v[0]
            ) for k, v in e.items() if k in ('loc', 'input')}
         for e in error.errors()
         ]


def create_invoice_number(id: int):
    return "F" + str(date.today().strftime('%y%m%d')) + f"{id:03d}"


def capitalize_dict(data: dict) -> dict:
    result = {}

    for k, v in data.items():

        if isinstance(v, str):

            match k:
                case "nif":
                    result[k] = v.upper()

                case "name" | "street" | "city":
                    result[k] = ' '.join(word.capitalize() for word in v.split())

                case "community" | "hashed_password" | "email" | "status" | "payment_method":
                    result[k] = v

                case _:
                    result[k] = v.capitalize()

        else:
            result[k] = v

    return result
                    

def serialize(instance: SQLITE_MODEL) -> dict:
    schema: PYDANTIC_SCHEMA = MODEL_TO_SCHEMA.get(type(instance))

    if schema is None:
        raise ValueError(f"No hay esquema de salida registrado para {type(instance).__name__}")

    return schema.model_validate(instance).model_dump(mode="json")


def fmt_euro(amount: float) -> str:
        return f"{amount:,.2f} €".replace(",", ".")