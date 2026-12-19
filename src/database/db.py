
import os
import sqlite3
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

DEFAULT_DATABASE_PATH = BASE_DIR / "portal.db"

DATABASE_PATH = Path(
    os.environ.get("DATABASE_PATH", str(DEFAULT_DATABASE_PATH))
).expanduser().resolve()

DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)


def get_db_connection():
    connection = sqlite3.connect(DATABASE_PATH)

    connection.row_factory = sqlite3.Row

    connection.execute("PRAGMA foreign_keys = ON")

    return connection
