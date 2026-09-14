from database.engine_db import engine
from sqlalchemy import text

with engine.connect() as conn:
    # 1. Renombrar la tabla vieja
    conn.execute(text("ALTER TABLE users RENAME TO users_old"))
    conn.commit()

# 2. Recrear la tabla con el esquema correcto desde tus modelos actuales
from database.models import Base
Base.metadata.create_all(engine)  # crea "users" de nuevo, ahora con failed_attempts y locked_until

# 3. Copiar los datos viejos a la tabla nueva
#    failed_attempts y locked_until no existían -> se rellenan con sus defaults (0 y NULL)
with engine.connect() as conn:
    conn.execute(text("""
        INSERT INTO users (id, name, email, hashed_password, status, failed_attempts, locked_until)
        SELECT id, name, email, hashed_password, status, 0, NULL FROM users_old
    """))
    conn.commit()

    # 4. Borrar la tabla vieja
    conn.execute(text("DROP TABLE users_old"))
    conn.commit()

print("Tabla 'users' recreada correctamente con failed_attempts y locked_until.")