from database.session import get_db
from sqlalchemy import (
    inspect, String, Text, Date, DateTime, Float, Integer, Numeric, or_, cast)
from sqlalchemy.orm import joinedload
from front.assets.texts import SQLITE_ERRORS, SQLITE_MODEL
from src.errors import DatabaseError, NotFoundError
from database.models import InvoiceItem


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
        query = db.query(model)
        query = _with_relations_loaded(query, model)
        finded = query.filter(model.id == id).first()

        if not finded:
            raise DatabaseError(NotFoundError(model))

        return finded


def read_all(model: type[SQLITE_MODEL]) -> list[SQLITE_MODEL]:
    with get_db() as db:
        query = db.query(model)
        query = _with_relations_loaded(query, model)

        return query.all()


def read_by_field(field: str, model: type[SQLITE_MODEL], value) -> list[SQLITE_MODEL]:
    with get_db() as db:
        query = db.query(model)
        query = _with_relations_loaded(query, model)
        model_field = getattr(model, field)

        return query.filter(model_field == value).all()


def read_one_by_field(field: str, model: type[SQLITE_MODEL], value) -> SQLITE_MODEL | None:
    with get_db() as db:
        query = db.query(model)
        query = _with_relations_loaded(query, model)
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


def sync_invoice_items(invoice_id: int, final_items: list[dict]):
    with get_db() as db:
        existing_items = db.query(InvoiceItem).filter(InvoiceItem.invoice_id == invoice_id).all()
        existing_ids = {item.id for item in existing_items}
        final_ids = {item["id"] for item in final_items if "id" in item}

        ids_to_delete = existing_ids - final_ids
        for item in existing_items:
            if item.id in ids_to_delete:
                db.delete(item)

        for item_data in final_items:
            item_id = item_data.get("id")

            if item_id and item_id in existing_ids:
                db.query(InvoiceItem).filter(InvoiceItem.id == item_id).update({
                    "quantity": item_data["quantity"],
                    "unit_price": item_data["unit_price"],
                    "total": item_data["total"],
                })
            else:
                item_data.pop("id", None)
                new_item = InvoiceItem(invoice_id=invoice_id, **item_data)
                db.add(new_item)

        try:
            db.commit()
        except SQLITE_ERRORS as e:
            db.rollback()
            raise DatabaseError(e)
        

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


def _with_relations_loaded(query, model: type[SQLITE_MODEL]):
    mapper = inspect(model)

    for rel in mapper.relationships:
        option = joinedload(rel.class_attribute)

        for sub_rel in rel.mapper.relationships:
            if sub_rel.mapper.class_ is model:
                continue

            option = option.joinedload(sub_rel.class_attribute)

        query = query.options(option)

    return query


def generic_search(model: type[SQLITE_MODEL], texto: str) -> list:
    with get_db() as db:
        query = db.query(model)
        query = _with_relations_loaded(query, model)

        if not texto:
            return query.all()

        mapper = inspect(model)

        str_columns = [
            col for col in mapper.columns
            if isinstance(col.type, (String, Text))
        ]

        castable_columns = [
            col for col in mapper.columns
            if isinstance(col.type, (Date, DateTime, Float, Integer, Numeric))
        ]

        if not str_columns and not castable_columns:
            return []

        conditions = [col.ilike(f"%{texto}%") for col in str_columns]
        conditions += [cast(col, String).ilike(f"%{texto}%") for col in castable_columns]

        return query.filter(or_(*conditions)).all()