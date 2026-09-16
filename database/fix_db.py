from database.engine_db import engine
from sqlalchemy import text
from database.models import Base


with engine.connect() as conn:
    conn.execute(text("ALTER TABLE invoices RENAME TO invoices_old"))
    conn.commit()


Base.metadata.create_all(engine)


with engine.connect() as conn:
    conn.execute(text("""
        INSERT INTO invoices (
            id, invoice_number, client_id, date, due_date,
            subtotal, iva, discount, payment_method, total, status
        )
        SELECT
            id, invoice_number, client_id, date, due_date,
            subtotal, iva, discount, payment_method, total, status
        FROM invoices_old
    """))
    conn.commit()

    conn.execute(text("DROP TABLE invoices_old"))
    conn.commit()

print("Tabla 'invoices' recreada correctamente con due_date nullable.")