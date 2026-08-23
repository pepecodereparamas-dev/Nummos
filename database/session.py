from contextlib import contextmanager
from sqlalchemy.orm import sessionmaker
from database.engine_db import engine


SessionLocal = sessionmaker(
    bind=engine, 
    autoflush=False, 
    autocommit=False
    )

@contextmanager
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()