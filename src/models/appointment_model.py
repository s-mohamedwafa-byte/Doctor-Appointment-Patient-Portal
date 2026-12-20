from datetime import datetime

from src.database.db import get_db_connection
from src.repositories.appointment_repository import AppointmentRepository


# =========================
# REPOSITORY INITIALIZATION
# =========================

def get_appointment_repository():
    return AppointmentRepository(get_db_connection)


# =========================
# HELPER: Check Future Slot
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
    return get_appointment_repository().book_appointment(
        patient_id,
        doctor_id,
        slot_id,
        is_future_slot
    )


# =========================
# FR-10: View Patient Appointments
# =========================

def get_patient_appointments(patient_id):
    return get_appointment_repository().get_patient_appointments(
        patient_id
    )


# =========================
# FR-11: Cancel Appointment
# =========================

def cancel_appointment(appointment_id, patient_id):
    return get_appointment_repository().cancel_appointment(
        appointment_id,
        patient_id
    )


# =========================
# FR-12: Reschedule Appointment
# =========================

def reschedule_appointment(
    appointment_id,
    patient_id,
    new_slot_id
):
    return get_appointment_repository().reschedule_appointment(
        appointment_id,
        patient_id,
        new_slot_id,
        is_future_slot
    )


# =========================
# FR-14: View Doctor Appointments
# =========================

def get_doctor_appointments(doctor_id):
    return get_appointment_repository().get_doctor_appointments(
        doctor_id
    )


# =========================
# FR-15: Update Appointment Status
# =========================

def update_appointment_status(
    appointment_id,
    doctor_id,
    new_status
):
    return get_appointment_repository().update_appointment_status(
        appointment_id,
        doctor_id,
        new_status
    )