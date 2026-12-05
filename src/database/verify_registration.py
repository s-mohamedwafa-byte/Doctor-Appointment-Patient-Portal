
from src.database.db import get_db_connection

db = get_db_connection()

user = db.execute("""
    SELECT userId, fullName, email, passwordHash, role
    FROM Users
    ORDER BY userId DESC
    LIMIT 1
""").fetchone()

if user:
    profile = db.execute("""
        SELECT patientId
        FROM PatientProfiles
        WHERE patientId = ?
    """, (user["userId"],)).fetchone()

    print("USER FOUND:", user["fullName"])
    print("EMAIL:", user["email"])
    print("ROLE:", user["role"])
    print("PASSWORD HASHED:", user["passwordHash"] != "")
    print("PATIENT PROFILE CREATED:", profile is not None)

else:
    print("No registered users found.")

db.close()
