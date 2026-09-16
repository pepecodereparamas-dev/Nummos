from database.session import get_db
from sqlalchemy import inspect, String, Text, or_
from sqlalchemy.orm import joinedload
from front.assets.texts import SQLITE_ERRORS, SQLITE_MODEL
from src.errors import DatabaseError, NotFoundError
from database.models import Client


def create(data: dict, model: type[SQLITE_MODEL]) -> SQLITE_MODEL|None:

    with get_db() as db:
        model_db = model(**data)
        db.add(model_db)

        try:
            db.commit()

        except SQLITE_ERRORS as e:
            db.rollback()
            raise DatabaseError(e)

        db.refresh(model_db)
        return model_db


def read_one(model: type[SQLITE_MODEL], id: int) -> SQLITE_MODEL:

    with get_db() as db:

        finded = db.query(model).filter(model.id == id).first()

        if not finded:
            raise DatabaseError(NotFoundError(model))

        return finded


def read_all(model: type[SQLITE_MODEL]) -> list[SQLITE_MODEL]:

    with get_db() as db:
        query = db.query(model)

        mapper = inspect(model)
        for rel in mapper.relationships:
            query = query.options(joinedload(rel.class_attribute))

        return query.all()


def read_by_field(field: str, model: type[SQLITE_MODEL], value) -> SQLITE_MODEL | None:
    with get_db() as db:
        query = db.query(model)
        model_field = getattr(model, field)

        return query.filter(model_field == value).all()


def read_one_by_field(field: str, model: type[SQLITE_MODEL], value) -> SQLITE_MODEL | None:
    with get_db() as db:
        query = db.query(model)
        model_field = getattr(model, field)

        return query.filter(model_field == value).first()


def update(model: type[SQLITE_MODEL], id: int, fields: list[str], values: list[str]):

    with get_db() as db:

        model_db = db.get(model, id)

        if model_db is None:
            raise DatabaseError(f"No existe {model.__name__} con id {id}")

        for f, v in zip(fields, values):
            setattr(model_db, f, v) 

        db.add(model_db)

        try:
            db.commit()       

        except SQLITE_ERRORS as e:
            db.rollback()
            raise DatabaseError(e)

        db.refresh(model_db)

    return model_db
        

def delete(model: type[SQLITE_MODEL], id: int):

    with get_db() as db:

        model_db = db.get(model, id)

        if model_db is None:
            raise DatabaseError(f"No existe {model.__name__} con id {id}")
        
        db.delete(model_db)

        try:
            db.commit()

        except SQLITE_ERRORS as e:
            db.rollback()
            raise DatabaseError(e)

    return model_db


def generic_search(model: type[SQLITE_MODEL], texto: str) -> list:

    with get_db() as db:

        if not texto:
            return db.query(model).all()

        mapper = inspect(model)
        str_columns = [
            col for col in mapper.columns
            if isinstance(col.type, (String, Text))
        ]

        if not str_columns:
            return []

        conditions = [col.ilike(f"%{texto}%") for col in str_columns]

        return db.query(model).filter(or_(*conditions)).all()