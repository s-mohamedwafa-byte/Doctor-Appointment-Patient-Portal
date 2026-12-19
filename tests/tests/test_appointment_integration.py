from datetime import date, timedelta


def login_as(client, user_id, role):
    with client.session_transaction() as session:
        session["user_id"] = user_id
        session["user_role"] = role


# =========================
# FR-09: Booking Integration
# =========================

def test_patient_can_open_booking_page(client, appointment_data):
    data = appointment_data

    login_as(client, data["patient_id"], "patient")

    response = client.get(
        f"/doctors/{data['doctor_id']}/book"
    )

    assert response.status_code == 200
    assert b"Book an Appointment" in response.data


def test_patient_can_book_appointment(client, appointment_data):
    data = appointment_data

    login_as(client, data["patient_id"], "patient")

    response = client.post(
        f"/doctors/{data['doctor_id']}/book",
        data={"slotId": data["slot_id"]}
    )

    assert response.status_code == 302
    assert "/patient/appointments" in response.location


# =========================
# FR-10: Patient Appointments
# =========================

def test_patient_can_view_appointments(client, appointment_data):
    data = appointment_data

    login_as(client, data["patient_id"], "patient")

    response = client.get("/patient/appointments")

    assert response.status_code == 200
    assert b"My Appointments" in response.data


# =========================
# FR-11: Cancellation
# =========================

def test_patient_can_cancel_appointment(client, appointment_data):
    data = appointment_data

    from src.models.appointment_model import book_appointment

    success, _ = book_appointment(
        data["patient_id"],
        data["doctor_id"],
        data["slot_id"]
    )

    assert success is True

    appointments = client.application
    from src.models.appointment_model import get_patient_appointments

    patient_appointments = get_patient_appointments(
        data["patient_id"]
    )

    appointment_id = patient_appointments[0]["appointmentId"]

    login_as(client, data["patient_id"], "patient")

    response = client.post(
        f"/patient/appointments/{appointment_id}/cancel"
    )

    assert response.status_code == 302
    assert "/patient/appointments" in response.location


# =========================
# FR-12: Rescheduling
# =========================

def test_patient_can_open_reschedule_page(client, appointment_data):
    data = appointment_data

    from src.models.appointment_model import book_appointment

    book_appointment(
        data["patient_id"],
        data["doctor_id"],
        data["slot_id"]
    )

    from src.models.appointment_model import get_patient_appointments

    appointments = get_patient_appointments(data["patient_id"])
    appointment_id = appointments[0]["appointmentId"]

    login_as(client, data["patient_id"], "patient")

    response = client.get(
        f"/patient/appointments/{appointment_id}/reschedule"
    )

    assert response.status_code == 200
    assert b"Reschedule Appointment" in response.data


def test_patient_can_reschedule_appointment(client, appointment_data):
    data = appointment_data

    from src.models.appointment_model import book_appointment

    book_appointment(
        data["patient_id"],
        data["doctor_id"],
        data["slot_id"]
    )

    from src.models.appointment_model import get_patient_appointments

    appointments = get_patient_appointments(data["patient_id"])
    appointment_id = appointments[0]["appointmentId"]

    login_as(client, data["patient_id"], "patient")

    response = client.post(
        f"/patient/appointments/{appointment_id}/reschedule",
        data={"slotId": data["second_slot_id"]}
    )

    assert response.status_code == 302
    assert "/patient/appointments" in response.location


# =========================
# FR-14: Doctor Appointments
# =========================

def test_doctor_can_view_appointments(client, appointment_data):
    data = appointment_data

    login_as(client, data["doctor_id"], "doctor")

    response = client.get("/doctor/appointments")

    assert response.status_code == 200
    assert b"My Patient Appointments" in response.data


# =========================
# FR-13: Manage Availability
# =========================

def test_doctor_can_open_availability_page(client, appointment_data):
    data = appointment_data

    login_as(client, data["doctor_id"], "doctor")

    response = client.get(
        f"/doctors/{data['doctor_id']}/manage-availability"
    )

    assert response.status_code == 200
    assert b"Manage Availability" in response.data


def test_doctor_can_add_availability(client, appointment_data):
    data = appointment_data

    login_as(client, data["doctor_id"], "doctor")

    future_date = (
        date.today() + timedelta(days=14)
    ).isoformat()

    response = client.post(
        f"/doctors/{data['doctor_id']}/manage-availability",
        data={
            "date": future_date,
            "startTime": "14:00",
            "endTime": "14:30"
        }
    )

    assert response.status_code == 200
    assert b"Availability slot added successfully" in response.data


# =========================
# Authorization
# =========================

def test_patient_cannot_manage_doctor_availability(
    client, appointment_data
):
    data = appointment_data

    login_as(client, data["patient_id"], "patient")

    response = client.get(
        f"/doctors/{data['doctor_id']}/manage-availability"
    )

    assert response.status_code == 302


def test_doctor_cannot_manage_another_doctors_availability(
    client, appointment_data
):
    data = appointment_data

    login_as(client, data["another_doctor_id"], "doctor")

    response = client.get(
        f"/doctors/{data['doctor_id']}/manage-availability"
    )

    assert response.status_code == 302