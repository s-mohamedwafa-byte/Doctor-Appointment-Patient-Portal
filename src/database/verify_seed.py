from src.database.db import get_db_connection

db = get_db_connection()

try:
    doctors = db.execute("""
        SELECT COUNT(*) FROM Users
        WHERE role = 'doctor'
          AND email LIKE 'dr.%@mediportal.test'
    """).fetchone()[0]

    patients = db.execute("""
        SELECT COUNT(*) FROM Users
        WHERE role = 'patient'
          AND email LIKE 'patient.%@mediportal.test'
    """).fetchone()[0]

    slots = db.execute("""
        SELECT COUNT(*) FROM AvailabilitySlots
        WHERE doctorId IN (
            SELECT userId FROM Users
            WHERE role = 'doctor'
              AND email LIKE 'dr.%@mediportal.test'
        )
        AND isAvailable = 1
    """).fetchone()[0]

    print("Doctors:", doctors)
    print("Patients:", patients)
    print("Available slots:", slots)

finally:
    db.close()