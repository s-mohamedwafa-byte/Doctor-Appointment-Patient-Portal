import sqlite3
import sys
from pathlib import Path

import pytest

# Add the project root to Python's import path.
PROJECT_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(PROJECT_ROOT))

from src.models import user_model, doctor_model


@pytest.fixture
def isolated_database(tmp_path, monkeypatch):
    database_path = tmp_path / "test_portal.db"

    schema_path = (
        PROJECT_ROOT / "src" / "database" / "schema.sql"
    )

    connection = sqlite3.connect(str(database_path))
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(
        schema_path.read_text(encoding="utf-8")
    )
    connection.close()

    def get_test_connection():
        db = sqlite3.connect(str(database_path))
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        return db

    monkeypatch.setattr(
        user_model,
        "get_db_connection",
        get_test_connection
    )

    monkeypatch.setattr(
        doctor_model,
        "get_db_connection",
        get_test_connection
    )

    return database_path


@pytest.fixture
def client(isolated_database):
    from src.app import app

    app.config.update(
        TESTING=True,
        SECRET_KEY="test-only-secret-key"
    )

    with app.test_client() as test_client:
        yield test_client