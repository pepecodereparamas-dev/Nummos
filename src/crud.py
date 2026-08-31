from database.session import get_db
from typing import TypeVar
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.exc import (
    IntegrityError, DataError, OperationalError, SQLAlchemyError
)
from src.errors import DatabaseError, NotFoundError

SQLITE_ERRORS = (IntegrityError, DataError, OperationalError, SQLAlchemyError)
SQLITE_MODEL = TypeVar("SQLAlchemyModel", bound=DeclarativeBase)

def create(data: dict, model: type[SQLITE_MODEL]) -> None:

    with get_db() as db:
        model_db = model(**data)
        db.add(model_db)

        try:
            db.commit()

        except SQLITE_ERRORS as e:
            db.rollback()
            raise DatabaseError(e)

        db.refresh(model_db)


def read_one(model: type[SQLITE_MODEL], id: int) -> SQLITE_MODEL:

    with get_db() as db:

        finded = db.query(model).filter(model.id == id).first()

        if not finded:
            raise DatabaseError(NotFoundError(model))

        return finded


def read_all(model: type[SQLITE_MODEL]) -> list[SQLITE_MODEL]:

    with get_db() as db:
        return db.query(model).all()


def update(model: type[SQLITE_MODEL], id: int, fields: list[str], values: list[str]):

    with get_db() as db:

        model_db = read_one(model, id)

        for f, v in zip(fields, values):
            setattr(model_db, f, v) 

        db.add(model_db)

        try:
            db.commit()       

        except SQLITE_ERRORS as e:
            db.rollback()
            raise DatabaseError(e)

        db.refresh(model_db)
        

def delete(model: type[SQLITE_MODEL], id: int):

    with get_db() as db:

        model_db = read_one(model, id)
        db.delete(model_db)

        try:
            db.commit()

        except SQLITE_ERRORS as e:
            db.rollback()
            raise e

