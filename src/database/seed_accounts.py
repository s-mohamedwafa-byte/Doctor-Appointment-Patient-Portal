
from werkzeug.security import generate_password_hash
from src.database.db import get_db_connection

PASSWORD = "testpass123"

doctors = [
    ("Ahmed Hassan", "dr.ahmed@mediportal.test", "01010000001", "Cardiology", "Specialist in heart health and cardiovascular care."),
    ("Mariam Ali", "dr.mariam@mediportal.test", "01010000002", "Dermatology", "Specialist in skin conditions and acne treatment."),
    ("Omar Ibrahim", "dr.omar@mediportal.test", "01010000003", "Pediatrics", "Specialist in children's health and preventive care."),
    ("Nour Mohamed", "dr.nour@mediportal.test", "01010000004", "Orthopedics", "Specialist in bones, joints, and musculoskeletal conditions."),
    ("Youssef Adel", "dr.youssef@mediportal.test", "01010000005", "Neurology", "Specialist in nervous system disorders and headaches."),
    ("Salma Khaled", "dr.salma@mediportal.test", "01010000006", "Ophthalmology", "Specialist in eye examinations and eye health."),
    ("Karim Mostafa", "dr.karim@mediportal.test", "01010000007", "Dentistry", "Specialist in dental care and oral health."),
    ("Hana Samir", "dr.hana@mediportal.test", "01010000008", "Gynecology", "Specialist in women's reproductive health."),
    ("Mahmoud Tarek", "dr.mahmoud@mediportal.test", "01010000009", "Internal Medicine", "Specialist in adult health and chronic conditions."),
    ("Laila Hossam", "dr.laila@mediportal.test", "01010000010", "ENT", "Specialist in ear, nose, and throat conditions.")
]

patients = [
    ("Ali Mahmoud", "patient.ali@mediportal.test", "01120000001"),
    ("Mona Ahmed", "patient.mona@mediportal.test", "01120000002"),
    ("Omar Khalil", "patient.omar@mediportal.test", "01120000003"),
    ("Sara Mostafa", "patient.sara@mediportal.test", "01120000004"),
    ("Hassan Ibrahim", "patient.hassan@mediportal.test", "01120000005"),
    ("Farah Samir", "patient.farah@mediportal.test", "01120000006"),
    ("Amr Youssef", "patient.amr@mediportal.test", "01120000007"),
    ("Nadia Adel", "patient.nadia@mediportal.test", "01120000008"),
    ("Mostafa Hany", "patient.mostafa@mediportal.test", "01120000009"),
    ("Reem Tamer", "patient.reem@mediportal.test", "01120000010")
]

slots = [
    ("2027-01-04", "09:00", "10:00"),
    ("2027-01-05", "10:00", "11:00"),
    ("2027-01-06", "11:00", "12:00"),
    ("2027-01-07", "12:00", "13:00")
]


def seed_database():
    db = get_db_connection()

    try:
        db.execute("BEGIN")

        doctor_ids = []

        # Create or update doctors
        for name, email, phone, specialization, description in doctors:
            password_hash = generate_password_hash(PASSWORD)

            existing = db.execute(
                "SELECT userId, role FROM Users WHERE email = ?",
                (email,)
            ).fetchone()

            if existing:
                doctor_id = existing["userId"]

                if existing["role"] != "doctor":
                    raise ValueError(f"{email} belongs to a different role.")

                db.execute("""
                    UPDATE Users
                    SET fullName=?, passwordHash=?, phoneNumber=?, accountStatus='active'
                    WHERE userId=?
                """, (name, password_hash, phone, doctor_id))

            else:
                cursor = db.execute("""
                    INSERT INTO Users
                    (fullName, email, passwordHash, phoneNumber, role)
                    VALUES (?, ?, ?, ?, 'doctor')
                """, (name, email, password_hash, phone))

                doctor_id = cursor.lastrowid

            db.execute("""
                INSERT INTO DoctorProfiles (doctorId, specialization, description)
                VALUES (?, ?, ?)
                ON CONFLICT(doctorId) DO UPDATE SET
                    specialization=excluded.specialization,
                    description=excluded.description
            """, (doctor_id, specialization, description))

            doctor_ids.append(doctor_id)

        # Create or update patients
        for name, email, phone in patients:
            password_hash = generate_password_hash(PASSWORD)

            existing = db.execute(
                "SELECT userId, role FROM Users WHERE email = ?",
                (email,)
            ).fetchone()

            if existing:
                patient_id = existing["userId"]

                if existing["role"] != "patient":
                    raise ValueError(f"{email} belongs to a different role.")

                db.execute("""
                    UPDATE Users
                    SET fullName=?, passwordHash=?, phoneNumber=?, accountStatus='active'
                    WHERE userId=?
                """, (name, password_hash, phone, patient_id))

            else:
                cursor = db.execute("""
                    INSERT INTO Users
                    (fullName, email, passwordHash, phoneNumber, role)
                    VALUES (?, ?, ?, ?, 'patient')
                """, (name, email, password_hash, phone))

                patient_id = cursor.lastrowid

            db.execute("""
                INSERT OR IGNORE INTO PatientProfiles (patientId)
                VALUES (?)
            """, (patient_id,))

        # Add four available slots for every doctor
        for doctor_id in doctor_ids:
            for slot_date, start_time, end_time in slots:
                db.execute("""
                    INSERT OR IGNORE INTO AvailabilitySlots
                    (doctorId, date, startTime, endTime, isAvailable)
                    VALUES (?, ?, ?, ?, 1)
                """, (doctor_id, slot_date, start_time, end_time))

        db.commit()

        total_slots = db.execute("""
            SELECT COUNT(*) FROM AvailabilitySlots
            WHERE doctorId IN (
                SELECT doctorId FROM DoctorProfiles
                JOIN Users ON Users.userId = DoctorProfiles.doctorId
                WHERE Users.email LIKE 'dr.%@mediportal.test'
            )
        """).fetchone()[0]

        print("\nDATABASE SEEDING COMPLETED!")
        print("Doctors:", len(doctors))
        print("Patients:", len(patients))
        print("Availability slots:", total_slots)
        print("Password for all accounts:", PASSWORD)

    except Exception as error:
        db.rollback()
        print("SEEDING FAILED:", error)
        raise

    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
