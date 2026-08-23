import os
from pathlib import Path

def get_db_dir() -> Path:
    app = "IsAFact"
    local_appdata = os.environ["LOCALAPPDATA"]

    data_dir = Path(local_appdata)/app
    data_dir.mkdir(parents=True, exist_ok=True)

    return data_dir

DB_PATH = get_db_dir()/"isafact.db"