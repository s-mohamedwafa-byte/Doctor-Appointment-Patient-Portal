from datetime import datetime

from src.database.db import get_db_connection
from src.repositories.doctor_repository import DoctorRepository


# =========================
# REPOSITORY INITIALIZATION
# =========================

def get_doctor_repository():
    return DoctorRepository(get_db_connection)


# =========================
# FR-05: Get All Doctors
# =========================

def get_all_doctors():
    return get_doctor_repository().get_all_doctors()


# =========================
# FR-06: Search Doctors
# =========================

def search_doctors(search_term):
    return get_doctor_repository().search_doctors(search_term)


# =========================
# FR-07: Get Doctor Details
# =========================

def get_doctor_by_id(doctor_id):
    return get_doctor_repository().get_doctor_by_id(doctor_id)


# =========================
# FR-08: Get Available Slots
# =========================

def get_doctor_available_slots(doctor_id):
    return get_doctor_repository().get_available_slots(doctor_id)


# =========================
# FR-13: Add Availability Slot
# =========================

def add_availability_slot(
    doctor_id,
    slot_date,
    start_time,
    end_time
):
    try:
        # Validate date and time formats
        datetime.strptime(slot_date, "%Y-%m-%d")
        datetime.strptime(start_time, "%H:%M")
        datetime.strptime(end_time, "%H:%M")

        if start_time >= end_time:
            return False, "End time must be after start time."

        if datetime.strptime(
            f"{slot_date} {start_time}",
            "%Y-%m-%d %H:%M"
        ) <= datetime.now():
            return False, "Cannot add a slot in the past."

        return get_doctor_repository().insert_availability_slot(
            doctor_id,
            slot_date,
            start_time,
            end_time
        )

    except ValueError:
        return False, "Invalid date or time format."

    except Exception:
        return False, "An error occurred while adding availability."


# =========================
# Get All Doctor Slots
# =========================

def get_doctor_all_slots(doctor_id):
    return get_doctor_repository().get_all_slots(doctor_id)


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

    return get_doctor_repository().update_slot_availability(
        slot_id,
        doctor_id,
        is_available
    )