from sqlalchemy import create_engine
from database.db_path import DB_PATH
from database.models import Base

engine = create_engine(f"sqlite:///{DB_PATH}")
Base.metadata.create_all(engine)
    


