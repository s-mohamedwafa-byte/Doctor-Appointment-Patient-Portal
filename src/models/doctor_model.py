import sqlite3
from datetime import datetime

from src.database.db import get_db_connection


# =========================
# FR-05: Get All Doctors
# =========================

def get_all_doctors():
    connection = get_db_connection()

    try:
        return connection.execute("""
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
        connection.close()


# =========================
# FR-06: Search Doctors
# =========================

def search_doctors(search_term):
    connection = get_db_connection()

    try:
        return connection.execute("""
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
        connection.close()


# =========================
# FR-07: Get Doctor Details
# =========================

def get_doctor_by_id(doctor_id):
    connection = get_db_connection()

    try:
        return connection.execute("""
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
        connection.close()


# =========================
# FR-08: Get Available Slots
# =========================

def get_doctor_available_slots(doctor_id):
    connection = get_db_connection()

    try:
        return connection.execute("""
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
        connection.close()


# =========================
# FR-13: Add Availability Slot
# =========================

def add_availability_slot(
    doctor_id,
    slot_date,
    start_time,
    end_time
):
    connection = get_db_connection()

    try:
        # Validate date and time formats
        slot_datetime = datetime.strptime(
            slot_date, "%Y-%m-%d"
        )

        datetime.strptime(start_time, "%H:%M")
        datetime.strptime(end_time, "%H:%M")

        if start_time >= end_time:
            return False, "End time must be after start time."

        if datetime.strptime(
            f"{slot_date} {start_time}",
            "%Y-%m-%d %H:%M"
        ) <= datetime.now():
            return False, "Cannot add a slot in the past."

        connection.execute("BEGIN IMMEDIATE")

        # Check that the doctor exists
        doctor = connection.execute("""
            SELECT doctorId
            FROM DoctorProfiles
            WHERE doctorId = ?
        """, (doctor_id,)).fetchone()

        if doctor is None:
            connection.rollback()
            return False, "Doctor profile not found."

        # Prevent overlapping slots
        overlapping_slot = connection.execute("""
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
        )).fetchone()

        if overlapping_slot:
            connection.rollback()
            return False, "This slot overlaps with an existing slot."

        connection.execute("""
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

        connection.commit()

        return True, "Availability slot added successfully."

    except ValueError:
        connection.rollback()
        return False, "Invalid date or time format."

    except sqlite3.IntegrityError:
        connection.rollback()
        return False, "Could not create this availability slot."

    except Exception:
        connection.rollback()
        return False, "An error occurred while adding availability."

    finally:
        connection.close()


# =========================
# Get All Doctor Slots
# =========================

def get_doctor_all_slots(doctor_id):
    connection = get_db_connection()

    try:
        return connection.execute("""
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
        connection.close()


# =========================
# FR-13: Update Slot Availability
# =========================

def update_slot_availability(
    slot_id,
    doctor_id,
    is_available
):
    if is_available not in (0, 1):
        return False

    connection = get_db_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        # Prevent reopening a slot that has an appointment
        if is_available == 1:

            appointment = connection.execute("""
                SELECT appointmentId
                FROM Appointments
                WHERE slotId = ?
            """, (slot_id,)).fetchone()

            if appointment:
                connection.rollback()
                return False

        cursor = connection.execute("""
            UPDATE AvailabilitySlots
            SET isAvailable = ?
            WHERE slotId = ?
              AND doctorId = ?
        """, (
            is_available,
            slot_id,
            doctor_id
        ))

        connection.commit()

        return cursor.rowcount > 0

    except Exception:
        connection.rollback()
        return False

    finally:
        connection.close()