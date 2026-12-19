
import sqlite3
from pathlib import Path

import pytest

from src.models import user_model


@pytest.fixture
def isolated_database(tmp_path, monkeypatch):
    # Create a separate temporary database for every test.
    database_path = tmp_path / "test_portal.db"

    # Load the actual project schema.
    project_root = Path(__file__).resolve().parents[1]
    schema_path = project_root / "src" / "database" / "schema.sql"

    connection = sqlite3.connect(str(database_path))
    connection.execute("PRAGMA foreign_keys = ON")
    connection.executescript(
        schema_path.read_text(encoding="utf-8")
    )
    connection.close()

    # Redirect user_model database connections to the test database.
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
