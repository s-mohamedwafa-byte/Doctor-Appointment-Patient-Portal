
from werkzeug.security import generate_password_hash, check_password_hash
from src.database.db import get_db_connection


def create_user(full_name, email, password, phone_number,
                role="patient", specialization=None):

    # Only patients and doctors can register publicly
    if role not in ("patient", "doctor"):
        return False, "Invalid account type."

    if not full_name or not email or not password:
        return False, "Please complete all required fields."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    if role == "doctor" and not specialization:
        return False, "Please enter your specialization."

    password_hash = generate_password_hash(password)
    db = get_db_connection()

    try:
        cursor = db.execute(
            """
            INSERT INTO Users
            (fullName, email, passwordHash, phoneNumber, role)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                full_name.strip(),
                email.strip().lower(),
                password_hash,
                phone_number.strip(),
                role
            )
        )

        user_id = cursor.lastrowid

        if role == "patient":
            db.execute(
                """
                INSERT INTO PatientProfiles (patientId)
                VALUES (?)
                """,
                (user_id,)
            )

        elif role == "doctor":
            db.execute(
                """
                INSERT INTO DoctorProfiles
                (doctorId, specialization)
                VALUES (?, ?)
                """,
                (user_id, specialization.strip())
            )

        db.commit()

        return True, "Registration successful!"

    except Exception as error:
        db.rollback()

        if "UNIQUE constraint failed" in str(error):
            return False, "This email is already registered."

        raise

    finally:
        db.close()


def verify_password(stored_hash, password):
    return check_password_hash(stored_hash, password)


def authenticate_user(email, password):

    db = get_db_connection()

    try:
        user = db.execute(
            """
            SELECT userId, fullName, email, passwordHash,
                   role, accountStatus
            FROM Users
            WHERE email = ?
            """,
            (email.strip().lower(),)
        ).fetchone()

        if user is None:
            return None, "Invalid email or password."

        if user["accountStatus"] != "active":
            return None, "Your account is inactive."

        if not verify_password(user["passwordHash"], password):
            return None, "Invalid email or password."

        return user, "Login successful!"

    finally:
        db.close()


def get_patient_profile(user_id):

    db = get_db_connection()

    try:
        profile = db.execute(
            """
            SELECT
                Users.userId,
                Users.fullName,
                Users.email,
                Users.phoneNumber,
                PatientProfiles.dateOfBirth,
                PatientProfiles.address
            FROM Users
            JOIN PatientProfiles
                ON Users.userId = PatientProfiles.patientId
            WHERE Users.userId = ?
            AND Users.role = 'patient'
            """,
            (user_id,)
        ).fetchone()

        return profile

    finally:
        db.close()


def update_patient_profile(
    user_id, full_name, phone_number,
    date_of_birth, address
):

    if not full_name or not full_name.strip():
        return False, "Full name is required."

    db = get_db_connection()

    try:
        db.execute(
            """
            UPDATE Users
            SET fullName = ?, phoneNumber = ?
            WHERE userId = ? AND role = 'patient'
            """,
            (full_name.strip(), phone_number.strip(), user_id)
        )

        cursor = db.execute(
            """
            UPDATE PatientProfiles
            SET dateOfBirth = ?, address = ?
            WHERE patientId = ?
            """,
            (date_of_birth or None, address.strip(), user_id)
        )

        if cursor.rowcount == 0:
            db.rollback()
            return False, "Patient profile not found."

        db.commit()

        return True, "Profile updated successfully!"

    except Exception:
        db.rollback()
        raise

    finally:
        db.close()
