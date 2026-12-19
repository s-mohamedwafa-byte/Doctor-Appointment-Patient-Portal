from datetime import date, timedelta

import pytest

from src.models import appointment_model


# =========================
# Test Data Helpers
# =========================

@pytest.fixture
def appointment_data(isolated_database):
    import sqlite3

    connection = sqlite3.connect(str(isolated_database))
    connection.execute("PRAGMA foreign_keys = ON")

    # Create patient
    cursor = connection.execute("""
        INSERT INTO Users (
            fullName, email, passwordHash, role
        )
        VALUES (?, ?, ?, ?)
    """, (
        "Test Patient",
        "patient@test.com",
        "hashed_password",
        "patient"
    ))

    patient_id = cursor.lastrowid

    connection.execute("""
        INSERT INTO PatientProfiles (patientId)
        VALUES (?)
    """, (patient_id,))

    # Create doctor
    cursor = connection.execute("""
        INSERT INTO Users (
            fullName, email, passwordHash, role
        )
        VALUES (?, ?, ?, ?)
    """, (
        "Test Doctor",
        "doctor@test.com",
        "hashed_password",
        "doctor"
    ))

    doctor_id = cursor.lastrowid

    connection.execute("""
        INSERT INTO DoctorProfiles (
            doctorId, specialization, description
        )
        VALUES (?, ?, ?)
    """, (
        doctor_id,
        "Cardiology",
        "Test doctor description"
    ))

    # Create another patient
    cursor = connection.execute("""
        INSERT INTO Users (
            fullName, email, passwordHash, role
        )
        VALUES (?, ?, ?, ?)
    """, (
        "Another Patient",
        "patient2@test.com",
        "hashed_password",
        "patient"
    ))

    another_patient_id = cursor.lastrowid

    connection.execute("""
        INSERT INTO PatientProfiles (patientId)
        VALUES (?)
    """, (another_patient_id,))

    # Create another doctor
    cursor = connection.execute("""
        INSERT INTO Users (
            fullName, email, passwordHash, role
        )
        VALUES (?, ?, ?, ?)
    """, (
        "Another Doctor",
        "doctor2@test.com",
        "hashed_password",
        "doctor"
    ))

    another_doctor_id = cursor.lastrowid

    connection.execute("""
        INSERT INTO DoctorProfiles (
            doctorId, specialization
        )
        VALUES (?, ?)
    """, (
        another_doctor_id,
        "Neurology"
    ))

    # Create future availability slots
    future_date = (
        date.today() + timedelta(days=7)
    ).isoformat()

    cursor = connection.execute("""
        INSERT INTO AvailabilitySlots (
            doctorId, date, startTime, endTime, isAvailable
        )
        VALUES (?, ?, ?, ?, 1)
    """, (
        doctor_id,
        future_date,
        "10:00",
        "10:30"
    ))

    slot_id = cursor.lastrowid

    cursor = connection.execute("""
        INSERT INTO AvailabilitySlots (
            doctorId, date, startTime, endTime, isAvailable
        )
        VALUES (?, ?, ?, ?, 1)
    """, (
        doctor_id,
        future_date,
        "11:00",
        "11:30"
    ))

    second_slot_id = cursor.lastrowid

    connection.commit()
    connection.close()

    return {
        "patient_id": patient_id,
        "another_patient_id": another_patient_id,
        "doctor_id": doctor_id,
        "another_doctor_id": another_doctor_id,
        "slot_id": slot_id,
        "second_slot_id": second_slot_id,
        "future_date": future_date
    }


# =========================
# FR-09: Book Appointment
# =========================

def test_book_appointment_success(appointment_data):

    data = appointment_data

    success, message = appointment_model.book_appointment(
        data["patient_id"],
        data["doctor_id"],
        data["slot_id"]
    )

    assert success is True
    assert "successfully" in message.lower()


def test_book_unavailable_slot(appointment_data):

    data = appointment_data

    appointment_model.book_appointment(
        data["patient_id"],
        data["doctor_id"],
        data["slot_id"]
    )

    success, message = appointment_model.book_appointment(
        data["another_patient_id"],
        data["doctor_id"],
        data["slot_id"]
    )

    assert success is False
    assert "not available" in message.lower()


def test_prevent_double_booking(appointment_data):

    data = appointment_data

    first_result = appointment_model.book_appointment(
        data["patient_id"],
        data["doctor_id"],
        data["slot_id"]
    )

    second_result = appointment_model.book_appointment(
        data["another_patient_id"],
        data["doctor_id"],
        data["slot_id"]
    )

    assert first_result[0] is True
    assert second_result[0] is False


# =========================
# FR-10: View Patient Appointments
# =========================

def test_get_patient_appointments(appointment_data):

    data = appointment_data

    appointment_model.book_appointment(
        data["patient_id"],
        data["doctor_id"],
        data["slot_id"]
    )

    appointments = appointment_model.get_patient_appointments(
        data["patient_id"]
    )

    assert len(appointments) == 1
    assert appointments[0]["doctorId"] == data["doctor_id"]


def test_patient_cannot_see_another_patients_appointments(
    appointment_data
):

    data = appointment_data

    appointment_model.book_appointment(
        data["patient_id"],
        data["doctor_id"],
        data["slot_id"]
    )

    appointments = appointment_model.get_patient_appointments(
        data["another_patient_id"]
    )

    assert len(appointments) == 0


# =========================
# FR-11: Cancel Appointment
# =========================

def test_cancel_appointment_success(appointment_data):

    data = appointment_data

    appointment_model.book_appointment(
        data["patient_id"],
        data["doctor_id"],
        data["slot_id"]
    )

    appointments = appointment_model.get_patient_appointments(
        data["patient_id"]
    )

    appointment_id = appointments[0]["appointmentId"]

    success, message = appointment_model.cancel_appointment(
        appointment_id,
        data["patient_id"]
    )

    assert success is True

    appointments = appointment_model.get_patient_appointments(
        data["patient_id"]
    )

    assert appointments[0]["status"] == "cancelled"


def test_patient_cannot_cancel_another_patients_appointment(
    appointment_data
):

    data = appointment_data

    appointment_model.book_appointment(
        data["patient_id"],
        data["doctor_id"],
        data["slot_id"]
    )

    appointments = appointment_model.get_patient_appointments(
        data["patient_id"]
    )

    appointment_id = appointments[0]["appointmentId"]

    success, message = appointment_model.cancel_appointment(
        appointment_id,
        data["another_patient_id"]
    )

    assert success is False


# =========================
# FR-12: Reschedule Appointment
# =========================

def test_reschedule_appointment_success(appointment_data):

    data = appointment_data

    appointment_model.book_appointment(
        data["patient_id"],
        data["doctor_id"],
        data["slot_id"]
    )

    appointments = appointment_model.get_patient_appointments(
        data["patient_id"]
    )

    appointment_id = appointments[0]["appointmentId"]

    success, message = appointment_model.reschedule_appointment(
        appointment_id,
        data["patient_id"],
        data["second_slot_id"]
    )

    assert success is True

    appointments = appointment_model.get_patient_appointments(
        data["patient_id"]
    )

    assert appointments[0]["slotId"] == data["second_slot_id"]


# =========================
# FR-14: View Doctor Appointments
# =========================

def test_get_doctor_appointments(appointment_data):

    data = appointment_data

    appointment_model.book_appointment(
        data["patient_id"],
        data["doctor_id"],
        data["slot_id"]
    )

    appointments = appointment_model.get_doctor_appointments(
        data["doctor_id"]
    )

    assert len(appointments) == 1
    assert appointments[0]["patientName"] == "Test Patient"


# =========================
# FR-15: Update Appointment Status
# =========================

def test_doctor_can_confirm_appointment(appointment_data):

    data = appointment_data

    appointment_model.book_appointment(
        data["patient_id"],
        data["doctor_id"],
        data["slot_id"]
    )

    appointments = appointment_model.get_patient_appointments(
        data["patient_id"]
    )

    appointment_id = appointments[0]["appointmentId"]

    success, message = appointment_model.update_appointment_status(
        appointment_id,
        data["doctor_id"],
        "confirmed"
    )

    assert success is True

    appointments = appointment_model.get_patient_appointments(
        data["patient_id"]
    )

    assert appointments[0]["status"] == "confirmed"


def test_another_doctor_cannot_update_appointment(appointment_data):

    data = appointment_data

    appointment_model.book_appointment(
        data["patient_id"],
        data["doctor_id"],
        data["slot_id"]
    )

    appointments = appointment_model.get_patient_appointments(
        data["patient_id"]
    )

    appointment_id = appointments[0]["appointmentId"]

    success, message = appointment_model.update_appointment_status(
        appointment_id,
        data["another_doctor_id"],
        "confirmed"
    )

    assert success is False


def test_invalid_appointment_status(appointment_data):

    data = appointment_data

    appointment_model.book_appointment(
        data["patient_id"],
        data["doctor_id"],
        data["slot_id"]
    )

    appointments = appointment_model.get_patient_appointments(
        data["patient_id"]
    )

    appointment_id = appointments[0]["appointmentId"]

    success, message = appointment_model.update_appointment_status(
        appointment_id,
        data["doctor_id"],
        "invalid_status"
    )

    assert success is False