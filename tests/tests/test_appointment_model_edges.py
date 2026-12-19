import sqlite3
from datetime import date, timedelta

from src.models import appointment_model


def create_booking(data):
    """Create a valid appointment using the first available slot."""
    return appointment_model.book_appointment(
        data["patient_id"],
        data["doctor_id"],
        data["slot_id"]
    )


def test_is_future_slot_rejects_invalid_date():
    assert appointment_model.is_future_slot(
        "invalid-date",
        "10:00"
    ) is False


def test_booking_rejects_unavailable_slot(appointment_data, isolated_database):
    data = appointment_data

    connection = sqlite3.connect(str(isolated_database))
    connection.execute(
        "UPDATE AvailabilitySlots SET isAvailable = 0 WHERE slotId = ?",
        (data["slot_id"],)
    )
    connection.commit()
    connection.close()

    success, message = create_booking(data)

    assert success is False
    assert "not available" in message.lower()


def test_booking_rejects_past_slot(appointment_data, isolated_database):
    data = appointment_data

    yesterday = (date.today() - timedelta(days=1)).isoformat()

    connection = sqlite3.connect(str(isolated_database))
    connection.execute(
        """
        UPDATE AvailabilitySlots
        SET date = ?
        WHERE slotId = ?
        """,
        (yesterday, data["slot_id"])
    )
    connection.commit()
    connection.close()

    success, message = create_booking(data)

    assert success is False
    assert "past" in message.lower()


def test_booking_rejects_missing_patient_profile(appointment_data):
    data = appointment_data

    success, message = appointment_model.book_appointment(
        99999,
        data["doctor_id"],
        data["slot_id"]
    )

    assert success is False
    assert "profile not found" in message.lower()


def test_get_patient_appointments_returns_booking(appointment_data):
    data = appointment_data

    success, message = create_booking(data)
    assert success is True, message

    appointments = appointment_model.get_patient_appointments(
        data["patient_id"]
    )

    assert len(appointments) == 1
    assert appointments[0]["doctorId"] == data["doctor_id"]


def test_cancel_nonexistent_appointment(appointment_data):
    success, message = appointment_model.cancel_appointment(
        99999,
        appointment_data["patient_id"]
    )

    assert success is False
    assert "not found" in message.lower()


def test_cancel_completed_appointment(appointment_data, isolated_database):
    data = appointment_data

    success, message = create_booking(data)
    assert success is True, message

    connection = sqlite3.connect(str(isolated_database))
    connection.execute(
        """
        UPDATE Appointments
        SET status = 'completed'
        WHERE patientId = ?
        """,
        (data["patient_id"],)
    )
    connection.commit()
    connection.close()

    success, message = appointment_model.cancel_appointment(
        1,
        data["patient_id"]
    )

    assert success is False
    assert "cannot be cancelled" in message.lower()


def test_successful_cancellation_releases_slot(
    appointment_data,
    isolated_database
):
    data = appointment_data

    success, message = create_booking(data)
    assert success is True, message

    connection = sqlite3.connect(str(isolated_database))
    appointment_id = connection.execute(
        "SELECT appointmentId FROM Appointments WHERE patientId = ?",
        (data["patient_id"],)
    ).fetchone()[0]
    connection.close()

    success, message = appointment_model.cancel_appointment(
        appointment_id,
        data["patient_id"]
    )

    assert success is True, message

    connection = sqlite3.connect(str(isolated_database))
    slot = connection.execute(
        "SELECT isAvailable FROM AvailabilitySlots WHERE slotId = ?",
        (data["slot_id"],)
    ).fetchone()

    appointment = connection.execute(
        "SELECT status, slotId FROM Appointments WHERE appointmentId = ?",
        (appointment_id,)
    ).fetchone()
    connection.close()

    assert slot[0] == 1
    assert appointment[0] == "cancelled"
    assert appointment[1] is None


def test_reschedule_nonexistent_appointment(appointment_data):
    success, message = appointment_model.reschedule_appointment(
        99999,
        appointment_data["patient_id"],
        appointment_data["second_slot_id"]
    )

    assert success is False
    assert "not found" in message.lower()


def test_reschedule_to_unavailable_slot(
    appointment_data,
    isolated_database
):
    data = appointment_data

    success, message = create_booking(data)
    assert success is True, message

    connection = sqlite3.connect(str(isolated_database))
    connection.execute(
        """
        UPDATE AvailabilitySlots
        SET isAvailable = 0
        WHERE slotId = ?
        """,
        (data["second_slot_id"],)
    )
    connection.commit()

    appointment_id = connection.execute(
        "SELECT appointmentId FROM Appointments WHERE patientId = ?",
        (data["patient_id"],)
    ).fetchone()[0]
    connection.close()

    success, message = appointment_model.reschedule_appointment(
        appointment_id,
        data["patient_id"],
        data["second_slot_id"]
    )

    assert success is False
    assert "not available" in message.lower()


def test_reschedule_to_same_slot(appointment_data):
    data = appointment_data

    success, message = create_booking(data)
    assert success is True, message

    appointments = appointment_model.get_patient_appointments(
        data["patient_id"]
    )
    appointment_id = appointments[0]["appointmentId"]

    success, message = appointment_model.reschedule_appointment(
        appointment_id,
        data["patient_id"],
        data["slot_id"]
    )

    assert success is False
    assert "current slot" in message.lower()


def test_successful_rescheduling_releases_old_slot(
    appointment_data,
    isolated_database
):
    data = appointment_data

    success, message = create_booking(data)
    assert success is True, message

    appointments = appointment_model.get_patient_appointments(
        data["patient_id"]
    )
    appointment_id = appointments[0]["appointmentId"]

    success, message = appointment_model.reschedule_appointment(
        appointment_id,
        data["patient_id"],
        data["second_slot_id"]
    )

    assert success is True, message

    connection = sqlite3.connect(str(isolated_database))

    old_slot = connection.execute(
        "SELECT isAvailable FROM AvailabilitySlots WHERE slotId = ?",
        (data["slot_id"],)
    ).fetchone()

    new_slot = connection.execute(
        "SELECT isAvailable FROM AvailabilitySlots WHERE slotId = ?",
        (data["second_slot_id"],)
    ).fetchone()

    updated_appointment = connection.execute(
        "SELECT slotId FROM Appointments WHERE appointmentId = ?",
        (appointment_id,)
    ).fetchone()

    connection.close()

    assert old_slot[0] == 1
    assert new_slot[0] == 0
    assert updated_appointment[0] == data["second_slot_id"]


def test_get_doctor_appointments_returns_booking(appointment_data):
    data = appointment_data

    success, message = create_booking(data)
    assert success is True, message

    appointments = appointment_model.get_doctor_appointments(
        data["doctor_id"]
    )

    assert len(appointments) == 1
    assert appointments[0]["patientId"] == data["patient_id"]


def test_update_appointment_rejects_invalid_status(appointment_data):
    success, message = appointment_model.update_appointment_status(
        1,
        appointment_data["doctor_id"],
        "invalid"
    )

    assert success is False
    assert "invalid" in message.lower()


def test_update_appointment_rejects_nonexistent_appointment(
    appointment_data
):
    success, message = appointment_model.update_appointment_status(
        99999,
        appointment_data["doctor_id"],
        "completed"
    )

    assert success is False
    assert "not found" in message.lower()


def test_doctor_can_complete_appointment(appointment_data):
    data = appointment_data

    success, message = create_booking(data)
    assert success is True, message

    appointments = appointment_model.get_patient_appointments(
        data["patient_id"]
    )
    appointment_id = appointments[0]["appointmentId"]

    success, message = appointment_model.update_appointment_status(
        appointment_id,
        data["doctor_id"],
        "completed"
    )

    assert success is True, message