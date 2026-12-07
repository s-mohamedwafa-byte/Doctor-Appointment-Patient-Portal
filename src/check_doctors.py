
from src.database.db import get_db_connection

db = get_db_connection()

rows = db.execute("""
    SELECT
        Users.userId,
        Users.fullName,
        Users.email,
        Users.accountStatus
    FROM Users
    JOIN DoctorProfiles
        ON Users.userId = DoctorProfiles.doctorId
""").fetchall()

for row in rows:
    print(dict(row))

db.close()
