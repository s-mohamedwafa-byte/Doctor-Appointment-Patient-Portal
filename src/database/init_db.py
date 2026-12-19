
import os
import sqlite3
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent

DATABASE_PATH = Path(
    os.environ.get(
        "DATABASE_PATH",
        str(BASE_DIR / "portal.db")
    )
).expanduser().resolve()

SCHEMA_PATH = BASE_DIR / "schema.sql"


def initialize_database():

    if not SCHEMA_PATH.exists():
        raise FileNotFoundError("schema.sql was not found!")

    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    connection = sqlite3.connect(DATABASE_PATH)

    try:
        connection.execute("PRAGMA foreign_keys = ON")

        schema = SCHEMA_PATH.read_text(encoding="utf-8")

        connection.executescript(schema)

        print("Database created successfully!")

        tables = connection.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """).fetchall()

        print("\nDatabase tables:")

        for table in tables:
            print(f"- {table[0]}")

        print(f"\nDatabase location: {DATABASE_PATH}")

    finally:
        connection.close()


if __name__ == "__main__":
    initialize_database()
