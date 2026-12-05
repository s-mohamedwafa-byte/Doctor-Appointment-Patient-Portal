
from src.database.db import get_db_connection

db = get_db_connection()

tables = db.execute(
    "SELECT name FROM sqlite_master WHERE type='table'"
).fetchall()

print("Database connection successful!")
print("\nTables found:")

for table in tables:
    print("-", table["name"])

db.close()
