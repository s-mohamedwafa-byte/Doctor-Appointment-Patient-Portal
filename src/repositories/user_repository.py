import sqlite3


class UserRepository:
    """
    Handles database operations related to users and patient profiles.

    The connection factory is injected to make database access
    easier to test and maintain.
    """

    def __init__(self, connection_factory):
        self.connection_factory = connection_factory

    def create_user(self, full_name, email, password_hash,
                    phone_number, role, specialization=None):

        db = self.connection_factory()

        try:
            cursor = db.execute(
                """
                INSERT INTO Users
                (fullName, email, passwordHash, phoneNumber, role)
                VALUES (?, ?, ?, ?, ?)
                """,
                (full_name, email, password_hash, phone_number, role)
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
                    (user_id, specialization)
                )

            db.commit()
            return user_id

        except Exception:
            db.rollback()
            raise

        finally:
            db.close()

    def get_user_by_email(self, email):

        db = self.connection_factory()

        try:
            return db.execute(
                """
                SELECT userId, fullName, email, passwordHash,
                       role, accountStatus
                FROM Users
                WHERE email = ?
                """,
                (email,)
            ).fetchone()

        finally:
            db.close()

    def get_patient_profile(self, user_id):

        db = self.connection_factory()

        try:
            return db.execute(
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

        finally:
            db.close()

    def update_patient_profile(
        self, user_id, full_name, phone_number,
        date_of_birth, address
    ):

        db = self.connection_factory()

        try:
            db.execute(
                """
                UPDATE Users
                SET fullName = ?, phoneNumber = ?
                WHERE userId = ? AND role = 'patient'
                """,
                (full_name, phone_number, user_id)
            )

            cursor = db.execute(
                """
                UPDATE PatientProfiles
                SET dateOfBirth = ?, address = ?
                WHERE patientId = ?
                """,
                (date_of_birth, address, user_id)
            )

            if cursor.rowcount == 0:
                db.rollback()
                return False

            db.commit()
            return True

        except Exception:
            db.rollback()
            raise

        finally:
            db.close()