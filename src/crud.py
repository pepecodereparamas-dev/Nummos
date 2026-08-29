from database.session import get_db
from typing import TypeVar
from pydantic import BaseModel
from sqlalchemy.orm import DeclarativeBase

PYDANTIC_SCHEMA = TypeVar("PydanticModel", bound=BaseModel)
SQLITE_MODEL = TypeVar("SQLAlchemyModel", bound=DeclarativeBase)

def create(schema_in: PYDANTIC_SCHEMA, model: type[SQLITE_MODEL]) -> None:
    with get_db() as db:
        model_db = model(**schema_in.model_dump())

        db.add(model_db)
        db.commit()
        db.refresh(model_db)


def read_one(model: type[SQLITE_MODEL], id: int) -> SQLITE_MODEL:
    with get_db() as db:
        return db.query(model).filter(model.id == id).first()


def read_all(model: type[SQLITE_MODEL]) -> list[SQLITE_MODEL]:
    with get_db() as db:
        return db.query(model).all()


def update(model: type[SQLITE_MODEL], id: int, fields: list[str], values: list[str]):
    with get_db() as db:
        model_db = read_one(model, id)

        for f, v in zip(fields, values):
            setattr(model_db, f, v)

        db.add(model_db)
        db.commit()
        db.refresh(model_db)
        

def delete(model: type[SQLITE_MODEL], id: int) -> bool:
    with get_db() as db:

        model_db = read_one(model, id)

        if not model_db:
            return False
        
        db.delete(model_db)
        db.commit()

        return True