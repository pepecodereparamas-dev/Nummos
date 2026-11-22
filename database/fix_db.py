from database.engine_db import engine
from sqlalchemy import text


VALUE_MAP = {
    "Efectivo": "CASH",
    "Tarjeta": "CARD",
    "Transferencia bancaria": "TRANSFER",
    "Bizum": "BIZUM",
    "Cash": "CASH",
    "Card": "CARD",
    "Transfer": "TRANSFER",
}


with engine.begin() as conn:

    for old_value, new_value in VALUE_MAP.items():

        result = conn.execute(
            text("""
                UPDATE invoices
                SET payment_method = :new_value
                WHERE payment_method = :old_value
            """),
            {
                "old_value": old_value,
                "new_value": new_value,
            },
        )

        if result.rowcount:
            print(
                f"{result.rowcount} fila(s): "
                f"{old_value!r} -> {new_value!r}"
            )


print("Base de datos reparada.")