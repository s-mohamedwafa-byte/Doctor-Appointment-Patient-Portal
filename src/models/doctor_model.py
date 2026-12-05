
from src.database.db import get_db_connection


def get_all_doctors():
    connection = get_db_connection()

    try:
        doctors = connection.execute("""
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

        return doctors

    finally:
        connection.close()

def search_doctors(search_term):
    connection = get_db_connection()

    try:
        doctors = connection.execute("""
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

        return doctors

    finally:
        connection.close()

def get_doctor_by_id(doctor_id):
    connection = get_db_connection()

    try:
        doctor = connection.execute("""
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

        return doctor

    finally:
        connection.close()

def get_doctor_available_slots(doctor_id):
    connection = get_db_connection()

    try:
        slots = connection.execute("""
            SELECT
                slotId,
                doctorId,
                date,
                startTime,
                endTime
            FROM AvailabilitySlots
            WHERE doctorId = ?
              AND isAvailable = 1
              AND date >= date('now')
            ORDER BY date, startTime
        """, (doctor_id,)).fetchall()

        return slots

    finally:
        connection.close()

def add_availability_slot(doctor_id, date, start_time, end_time):
    connection = get_db_connection()

    try:
        connection.execute("""
            INSERT INTO AvailabilitySlots (
                doctorId, date, startTime, endTime, isAvailable
            )
            VALUES (?, ?, ?, ?, 1)
        """, (doctor_id, date, start_time, end_time))

        connection.commit()
        return True, "Availability slot added successfully."

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        connection.close()


def get_doctor_all_slots(doctor_id):
    connection = get_db_connection()

    try:
        slots = connection.execute("""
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

        return slots

    finally:
        connection.close()

def update_slot_availability(slot_id, doctor_id, is_available):
    connection = get_db_connection()

    try:
        cursor = connection.execute("""
            UPDATE AvailabilitySlots
            SET isAvailable = ?
            WHERE slotId = ? AND doctorId = ?
        """, (is_available, slot_id, doctor_id))

        connection.commit()

        return cursor.rowcount > 0

    except Exception:
        connection.rollback()
        return False

    finally:
        connection.close()
