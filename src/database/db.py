
import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().parent / "portal.db"


def get_db_connection():
    connection = sqlite3.connect(DATABASE_PATH)

    # Return rows that can be accessed by column name
    connection.row_factory = sqlite3.Row

    # Enforce foreign key relationships
    connection.execute("PRAGMA foreign_keys = ON")

    return connection
