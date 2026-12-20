import sqlite3


class AppointmentRepository:
    """Handles database operations for appointments and availability slots."""

    def __init__(self, connection_factory):
        self.connection_factory = connection_factory

    # =========================
    # FR-09: Book Appointment
    # =========================

    def book_appointment(self, patient_id, doctor_id, slot_id, is_future_slot):
        db = self.connection_factory()

        try:
            db.execute("BEGIN IMMEDIATE")

            slot = db.execute("""
                SELECT *
                FROM AvailabilitySlots
                WHERE slotId = ? AND doctorId = ?
            """, (slot_id, doctor_id)).fetchone()

            if slot is None or slot["isAvailable"] != 1:
                db.rollback()
                return False, "Appointment slot is not available."

            if not is_future_slot(slot["date"], slot["startTime"]):
                db.rollback()
                return False, "Cannot book an appointment in the past."

            patient = db.execute("""
                SELECT patientId
                FROM PatientProfiles
                WHERE patientId = ?
            """, (patient_id,)).fetchone()

            if patient is None:
                db.rollback()
                return False, "Patient profile not found."

            db.execute("""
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

            db.execute("""
                UPDATE AvailabilitySlots
                SET isAvailable = 0
                WHERE slotId = ?
            """, (slot_id,))

            db.commit()
            return True, "Appointment booked successfully."

        except sqlite3.IntegrityError:
            db.rollback()
            return False, "This slot has already been booked."

        except Exception as error:
            db.rollback()
            return False, str(error)

        finally:
            db.close()

    # =========================
    # FR-10: Patient Appointments
    # =========================

    def get_patient_appointments(self, patient_id):
        db = self.connection_factory()

        try:
            return db.execute("""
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
            db.close()

    # =========================
    # FR-11: Cancel Appointment
    # =========================

    def cancel_appointment(self, appointment_id, patient_id):
        db = self.connection_factory()

        try:
            db.execute("BEGIN IMMEDIATE")

            appointment = db.execute("""
                SELECT slotId, status
                FROM Appointments
                WHERE appointmentId = ? AND patientId = ?
            """, (appointment_id, patient_id)).fetchone()

            if appointment is None:
                db.rollback()
                return False, "Appointment not found."

            if appointment["status"] not in ("scheduled", "confirmed"):
                db.rollback()
                return False, "This appointment cannot be cancelled."

            if appointment["slotId"] is not None:
                db.execute("""
                    UPDATE AvailabilitySlots
                    SET isAvailable = 1
                    WHERE slotId = ?
                """, (appointment["slotId"],))

            db.execute("""
                UPDATE Appointments
                SET status = 'cancelled',
                    slotId = NULL
                WHERE appointmentId = ? AND patientId = ?
            """, (appointment_id, patient_id))

            db.commit()
            return True, "Appointment cancelled successfully."

        except Exception as error:
            db.rollback()
            return False, str(error)

        finally:
            db.close()

    # =========================
    # FR-12: Reschedule Appointment
    # =========================

    def reschedule_appointment(
        self, appointment_id, patient_id, new_slot_id, is_future_slot
    ):
        db = self.connection_factory()

        try:
            db.execute("BEGIN IMMEDIATE")

            appointment = db.execute("""
                SELECT *
                FROM Appointments
                WHERE appointmentId = ? AND patientId = ?
            """, (appointment_id, patient_id)).fetchone()

            if appointment is None:
                db.rollback()
                return False, "Appointment not found."

            if appointment["status"] not in ("scheduled", "confirmed"):
                db.rollback()
                return False, "This appointment cannot be rescheduled."

            # Check current slot before checking availability.
            if appointment["slotId"] == new_slot_id:
                db.rollback()
                return False, "This is already your current slot."

            new_slot = db.execute("""
                SELECT *
                FROM AvailabilitySlots
                WHERE slotId = ?
                  AND doctorId = ?
                  AND isAvailable = 1
            """, (new_slot_id, appointment["doctorId"])).fetchone()

            if new_slot is None:
                db.rollback()
                return False, "New slot is not available."

            if not is_future_slot(new_slot["date"], new_slot["startTime"]):
                db.rollback()
                return False, "Cannot reschedule to a past date or time."

            # Assign the new slot.
            db.execute("""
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

            # Release the old slot.
            if appointment["slotId"] is not None:
                db.execute("""
                    UPDATE AvailabilitySlots
                    SET isAvailable = 1
                    WHERE slotId = ?
                """, (appointment["slotId"],))

            # Mark the new slot unavailable.
            db.execute("""
                UPDATE AvailabilitySlots
                SET isAvailable = 0
                WHERE slotId = ?
            """, (new_slot_id,))

            db.commit()
            return True, "Appointment rescheduled successfully."

        except sqlite3.IntegrityError:
            db.rollback()
            return False, "This slot has already been booked."

        except Exception as error:
            db.rollback()
            return False, str(error)

        finally:
            db.close()

    # =========================
    # FR-14: Doctor Appointments
    # =========================

    def get_doctor_appointments(self, doctor_id):
        db = self.connection_factory()

        try:
            return db.execute("""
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
            db.close()

    # =========================
    # FR-15: Update Appointment Status
    # =========================

    def update_appointment_status(
        self, appointment_id, doctor_id, new_status
    ):
        allowed_statuses = (
            "scheduled",
            "confirmed",
            "completed",
            "cancelled"
        )

        if new_status not in allowed_statuses:
            return False, "Invalid appointment status."

        db = self.connection_factory()

        try:
            db.execute("BEGIN IMMEDIATE")

            appointment = db.execute("""
                SELECT slotId, status
                FROM Appointments
                WHERE appointmentId = ? AND doctorId = ?
            """, (appointment_id, doctor_id)).fetchone()

            if appointment is None:
                db.rollback()
                return False, "Appointment not found."

            if appointment["status"] == "cancelled":
                db.rollback()
                return False, "Cancelled appointments cannot be updated."

            if new_status == "cancelled":

                if appointment["status"] not in ("scheduled", "confirmed"):
                    db.rollback()
                    return False, "This appointment cannot be cancelled."

                if appointment["slotId"] is not None:
                    db.execute("""
                        UPDATE AvailabilitySlots
                        SET isAvailable = 1
                        WHERE slotId = ?
                    """, (appointment["slotId"],))

                db.execute("""
                    UPDATE Appointments
                    SET status = 'cancelled',
                        slotId = NULL
                    WHERE appointmentId = ? AND doctorId = ?
                """, (appointment_id, doctor_id))

            else:
                db.execute("""
                    UPDATE Appointments
                    SET status = ?
                    WHERE appointmentId = ? AND doctorId = ?
                """, (new_status, appointment_id, doctor_id))

            db.commit()
            return True, "Appointment status updated successfully."

        except Exception as error:
            db.rollback()
            return False, str(error)

        finally:
            db.close()