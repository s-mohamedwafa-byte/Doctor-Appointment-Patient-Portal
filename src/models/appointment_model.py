import sqlite3
from datetime import datetime
from src.database.db import get_db_connection


# =========================
# Helper: Check Future Slot
# =========================

def is_future_slot(slot_date, start_time):
    try:
        slot_datetime = datetime.strptime(
            f"{slot_date} {start_time}",
            "%Y-%m-%d %H:%M"
        )
        return slot_datetime > datetime.now()
    except ValueError:
        return False


# =========================
# FR-09: Book Appointment
# =========================

def book_appointment(patient_id, doctor_id, slot_id):
    connection = get_db_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        slot = connection.execute("""
            SELECT *
            FROM AvailabilitySlots
            WHERE slotId = ? AND doctorId = ?
        """, (slot_id, doctor_id)).fetchone()

        if slot is None or slot["isAvailable"] != 1:
            connection.rollback()
            return False, "Appointment slot is not available."

        if not is_future_slot(slot["date"], slot["startTime"]):
            connection.rollback()
            return False, "Cannot book an appointment in the past."

        patient = connection.execute("""
            SELECT patientId
            FROM PatientProfiles
            WHERE patientId = ?
        """, (patient_id,)).fetchone()

        if patient is None:
            connection.rollback()
            return False, "Patient profile not found."

        connection.execute("""
            INSERT INTO Appointments (
                patientId, doctorId, slotId,
                date, startTime, endTime, status
            )
            VALUES (?, ?, ?, ?, ?, ?, 'scheduled')
        """, (
            patient_id,
            doctor_id,
            slot_id,
            slot["date"],
            slot["startTime"],
            slot["endTime"]
        ))

        connection.execute("""
            UPDATE AvailabilitySlots
            SET isAvailable = 0
            WHERE slotId = ?
        """, (slot_id,))

        connection.commit()
        return True, "Appointment booked successfully."

    except sqlite3.IntegrityError:
        connection.rollback()
        return False, "This slot has already been booked."

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        connection.close()


# =========================
# FR-10: View Patient Appointments
# =========================

def get_patient_appointments(patient_id):
    connection = get_db_connection()

    try:
        return connection.execute("""
            SELECT
                Appointments.*,
                Users.fullName AS doctorName,
                DoctorProfiles.specialization
            FROM Appointments
            JOIN Users
                ON Appointments.doctorId = Users.userId
            JOIN DoctorProfiles
                ON Appointments.doctorId = DoctorProfiles.doctorId
            WHERE Appointments.patientId = ?
            ORDER BY Appointments.date, Appointments.startTime
        """, (patient_id,)).fetchall()

    finally:
        connection.close()


# =========================
# FR-11: Cancel Appointment
# =========================

def cancel_appointment(appointment_id, patient_id):
    connection = get_db_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        appointment = connection.execute("""
            SELECT slotId, status
            FROM Appointments
            WHERE appointmentId = ? AND patientId = ?
        """, (appointment_id, patient_id)).fetchone()

        if appointment is None:
            connection.rollback()
            return False, "Appointment not found."

        if appointment["status"] not in ("scheduled", "confirmed"):
            connection.rollback()
            return False, "This appointment cannot be cancelled."

        if appointment["slotId"] is not None:
            connection.execute("""
                UPDATE AvailabilitySlots
                SET isAvailable = 1
                WHERE slotId = ?
            """, (appointment["slotId"],))

        connection.execute("""
            UPDATE Appointments
            SET status = 'cancelled',
                slotId = NULL
            WHERE appointmentId = ? AND patientId = ?
        """, (appointment_id, patient_id))

        connection.commit()
        return True, "Appointment cancelled successfully."

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        connection.close()


# =========================
# FR-12: Reschedule Appointment
# =========================

def reschedule_appointment(appointment_id, patient_id, new_slot_id):
    connection = get_db_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        appointment = connection.execute("""
            SELECT *
            FROM Appointments
            WHERE appointmentId = ? AND patientId = ?
        """, (appointment_id, patient_id)).fetchone()

        if appointment is None:
            connection.rollback()
            return False, "Appointment not found."

        if appointment["status"] not in ("scheduled", "confirmed"):
            connection.rollback()
            return False, "This appointment cannot be rescheduled."

        # IMPORTANT:
        # Check the current slot BEFORE checking availability.
        # The current slot is already marked unavailable.
        if appointment["slotId"] == new_slot_id:
            connection.rollback()
            return False, "This is already your current slot."

        # New slot must belong to the same doctor and be available
        new_slot = connection.execute("""
            SELECT *
            FROM AvailabilitySlots
            WHERE slotId = ?
              AND doctorId = ?
              AND isAvailable = 1
        """, (new_slot_id, appointment["doctorId"])).fetchone()

        if new_slot is None:
            connection.rollback()
            return False, "New slot is not available."

        if not is_future_slot(new_slot["date"], new_slot["startTime"]):
            connection.rollback()
            return False, "Cannot reschedule to a past date or time."

        # Assign the new slot
        connection.execute("""
            UPDATE Appointments
            SET slotId = ?,
                date = ?,
                startTime = ?,
                endTime = ?
            WHERE appointmentId = ?
        """, (
            new_slot_id,
            new_slot["date"],
            new_slot["startTime"],
            new_slot["endTime"],
            appointment_id
        ))

        # Release the old slot
        if appointment["slotId"] is not None:
            connection.execute("""
                UPDATE AvailabilitySlots
                SET isAvailable = 1
                WHERE slotId = ?
            """, (appointment["slotId"],))

        # Mark the new slot unavailable
        connection.execute("""
            UPDATE AvailabilitySlots
            SET isAvailable = 0
            WHERE slotId = ?
        """, (new_slot_id,))

        connection.commit()
        return True, "Appointment rescheduled successfully."

    except sqlite3.IntegrityError:
        connection.rollback()
        return False, "This slot has already been booked."

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        connection.close()


# =========================
# FR-14: View Doctor Appointments
# =========================

def get_doctor_appointments(doctor_id):
    connection = get_db_connection()

    try:
        return connection.execute("""
            SELECT
                Appointments.*,
                Users.fullName AS patientName,
                Users.phoneNumber AS patientPhone
            FROM Appointments
            JOIN PatientProfiles
                ON Appointments.patientId = PatientProfiles.patientId
            JOIN Users
                ON PatientProfiles.patientId = Users.userId
            WHERE Appointments.doctorId = ?
            ORDER BY Appointments.date, Appointments.startTime
        """, (doctor_id,)).fetchall()

    finally:
        connection.close()


# =========================
# FR-15: Update Appointment Status
# =========================

def update_appointment_status(appointment_id, doctor_id, new_status):

    allowed_statuses = (
        "scheduled",
        "confirmed",
        "completed",
        "cancelled"
    )

    if new_status not in allowed_statuses:
        return False, "Invalid appointment status."

    connection = get_db_connection()

    try:
        connection.execute("BEGIN IMMEDIATE")

        appointment = connection.execute("""
            SELECT slotId, status
            FROM Appointments
            WHERE appointmentId = ? AND doctorId = ?
        """, (appointment_id, doctor_id)).fetchone()

        if appointment is None:
            connection.rollback()
            return False, "Appointment not found."

        if appointment["status"] == "cancelled":
            connection.rollback()
            return False, "Cancelled appointments cannot be updated."

        if new_status == "cancelled":

            if appointment["status"] not in ("scheduled", "confirmed"):
                connection.rollback()
                return False, "This appointment cannot be cancelled."

            # Release the availability slot
            if appointment["slotId"] is not None:
                connection.execute("""
                    UPDATE AvailabilitySlots
                    SET isAvailable = 1
                    WHERE slotId = ?
                """, (appointment["slotId"],))

            # Preserve appointment history and release slot reference
            connection.execute("""
                UPDATE Appointments
                SET status = 'cancelled',
                    slotId = NULL
                WHERE appointmentId = ? AND doctorId = ?
            """, (appointment_id, doctor_id))

        else:
            connection.execute("""
                UPDATE Appointments
                SET status = ?
                WHERE appointmentId = ? AND doctorId = ?
            """, (new_status, appointment_id, doctor_id))

        connection.commit()
        return True, "Appointment status updated successfully."

    except Exception as error:
        connection.rollback()
        return False, str(error)

    finally:
        connection.close()
