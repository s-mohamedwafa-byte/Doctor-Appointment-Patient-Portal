import os
import sqlite3
import threading
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

DEFAULT_DATABASE_PATH = BASE_DIR / "portal.db"

DATABASE_PATH = Path(
    os.environ.get("DATABASE_PATH", str(DEFAULT_DATABASE_PATH))
).expanduser().resolve()

DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)


class DatabaseManager:
    """
    Singleton database manager.

    Only one manager instance exists in the application.
    Each request receives its own SQLite connection.
    """

    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)

        return cls._instance

    def __init__(self):
        if not hasattr(self, "_initialized"):
            self.database_path = DATABASE_PATH
            self._initialized = True

    def get_connection(self):
        connection = sqlite3.connect(self.database_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        return connection


# Shared Singleton instance
database_manager = DatabaseManager()


def get_db_connection():
    """Backward-compatible database connection function."""
    return database_manager.get_connection()