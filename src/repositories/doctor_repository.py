import sqlite3


class DoctorRepository:
    """Handles database operations for doctors and availability slots."""

    def __init__(self, connection_factory):
        self.connection_factory = connection_factory

    def get_all_doctors(self):
        db = self.connection_factory()

        try:
            return db.execute("""
                SELECT
                    Users.userId,
                    Users.fullName,
                    Users.email,
                    Users.phoneNumber,
                    DoctorProfiles.specialization,
                    DoctorProfiles.description
                FROM Users
                INNER JOIN DoctorProfiles
                    ON Users.userId = DoctorProfiles.doctorId
                WHERE Users.role = 'doctor'
                  AND Users.accountStatus = 'active'
                ORDER BY Users.fullName
            """).fetchall()
        finally:
            db.close()

    def search_doctors(self, search_term):
        db = self.connection_factory()

        try:
            return db.execute("""
                SELECT
                    Users.userId,
                    Users.fullName,
                    Users.email,
                    Users.phoneNumber,
                    DoctorProfiles.specialization,
                    DoctorProfiles.description
                FROM Users
                INNER JOIN DoctorProfiles
                    ON Users.userId = DoctorProfiles.doctorId
                WHERE Users.role = 'doctor'
                  AND Users.accountStatus = 'active'
                  AND (
                      Users.fullName LIKE ?
                      OR DoctorProfiles.specialization LIKE ?
                  )
                ORDER BY Users.fullName
            """, (
                f"%{search_term}%",
                f"%{search_term}%"
            )).fetchall()
        finally:
            db.close()

    def get_doctor_by_id(self, doctor_id):
        db = self.connection_factory()

        try:
            return db.execute("""
                SELECT
                    Users.userId,
                    Users.fullName,
                    Users.email,
                    Users.phoneNumber,
                    DoctorProfiles.specialization,
                    DoctorProfiles.description
                FROM Users
                INNER JOIN DoctorProfiles
                    ON Users.userId = DoctorProfiles.doctorId
                WHERE Users.userId = ?
                  AND Users.role = 'doctor'
                  AND Users.accountStatus = 'active'
            """, (doctor_id,)).fetchone()
        finally:
            db.close()

    def get_available_slots(self, doctor_id):
        db = self.connection_factory()

        try:
            return db.execute("""
                SELECT
                    slotId,
                    doctorId,
                    date,
                    startTime,
                    endTime
                FROM AvailabilitySlots
                WHERE doctorId = ?
                  AND isAvailable = 1
                  AND datetime(date || ' ' || startTime)
                        > datetime('now', 'localtime')
                ORDER BY date, startTime
            """, (doctor_id,)).fetchall()
        finally:
            db.close()

    def doctor_exists(self, db, doctor_id):
        return db.execute("""
            SELECT doctorId
            FROM DoctorProfiles
            WHERE doctorId = ?
        """, (doctor_id,)).fetchone() is not None

    def has_overlapping_slot(
        self, db, doctor_id, slot_date, start_time, end_time
    ):
        return db.execute("""
            SELECT slotId
            FROM AvailabilitySlots
            WHERE doctorId = ?
              AND date = ?
              AND startTime < ?
              AND endTime > ?
        """, (
            doctor_id,
            slot_date,
            end_time,
            start_time
        )).fetchone() is not None

    def insert_availability_slot(
        self, doctor_id, slot_date, start_time, end_time
    ):
        db = self.connection_factory()

        try:
            db.execute("BEGIN IMMEDIATE")

            if not self.doctor_exists(db, doctor_id):
                db.rollback()
                return False, "Doctor profile not found."

            if self.has_overlapping_slot(
                db, doctor_id, slot_date, start_time, end_time
            ):
                db.rollback()
                return False, "This slot overlaps with an existing slot."

            db.execute("""
                INSERT INTO AvailabilitySlots (
                    doctorId,
                    date,
                    startTime,
                    endTime,
                    isAvailable
                )
                VALUES (?, ?, ?, ?, 1)
            """, (
                doctor_id,
                slot_date,
                start_time,
                end_time
            ))

            db.commit()
            return True, "Availability slot added successfully."

        except sqlite3.IntegrityError:
            db.rollback()
            return False, "Could not create this availability slot."

        except Exception:
            db.rollback()
            raise

        finally:
            db.close()

    def get_all_slots(self, doctor_id):
        db = self.connection_factory()

        try:
            return db.execute("""
                SELECT
                    slotId,
                    doctorId,
                    date,
                    startTime,
                    endTime,
                    isAvailable
                FROM AvailabilitySlots
                WHERE doctorId = ?
                ORDER BY date, startTime
            """, (doctor_id,)).fetchall()
        finally:
            db.close()

    def update_slot_availability(
        self, slot_id, doctor_id, is_available
    ):
        db = self.connection_factory()

        try:
            db.execute("BEGIN IMMEDIATE")

            if is_available == 1:
                appointment = db.execute("""
                    SELECT appointmentId
                    FROM Appointments
                    WHERE slotId = ?
                """, (slot_id,)).fetchone()

                if appointment:
                    db.rollback()
                    return False

            cursor = db.execute("""
                UPDATE AvailabilitySlots
                SET isAvailable = ?
                WHERE slotId = ?
                  AND doctorId = ?
            """, (
                is_available,
                slot_id,
                doctor_id
            ))

            db.commit()
            return cursor.rowcount > 0

        except Exception:
            db.rollback()
            return False

        finally:
            db.close()