from src.models import appointment_model


def login_as(client, user_id, role):
    with client.session_transaction() as session:
        session["user_id"] = user_id
        session["user_role"] = role


# 1. Unauthenticated user cannot open booking page
def test_booking_requires_login(client, appointment_data):
    response = client.get(
        f"/doctors/{appointment_data['doctor_id']}/book"
    )

    assert response.status_code == 302
    assert "/login" in response.location


# 2. Doctor cannot book an appointment as a patient
def test_doctor_cannot_book_as_patient(client, appointment_data):
    login_as(
        client,
        appointment_data["doctor_id"],
        "doctor"
    )

    response = client.get(
        f"/doctors/{appointment_data['doctor_id']}/book"
    )

    assert response.status_code == 302


# 3. Booking page returns 404 for a nonexistent doctor
def test_booking_nonexistent_doctor(client, appointment_data):
    login_as(
        client,
        appointment_data["patient_id"],
        "patient"
    )

    response = client.get("/doctors/99999/book")

    assert response.status_code == 404


# 4. Patient cannot submit booking without selecting a slot
def test_booking_without_slot(client, appointment_data):
    login_as(
        client,
        appointment_data["patient_id"],
        "patient"
    )

    response = client.post(
        f"/doctors/{appointment_data['doctor_id']}/book",
        data={}
    )

    assert response.status_code == 200


# 5. Patient cannot view appointments without login
def test_patient_appointments_requires_login(client):
    response = client.get("/patient/appointments")

    assert response.status_code == 302
    assert "/login" in response.location


# 6. Patient cannot cancel appointments without login
def test_cancel_requires_login(client):
    response = client.post("/patient/appointments/1/cancel")

    assert response.status_code == 302
    assert "/login" in response.location


# 7. Patient cannot access another patient's reschedule page
def test_patient_cannot_reschedule_another_patients_appointment(
    client,
    appointment_data
):
    data = appointment_data

    success, message = appointment_model.book_appointment(
        data["patient_id"],
        data["doctor_id"],
        data["slot_id"]
    )

    assert success, message

    login_as(
        client,
        data["another_patient_id"],
        "patient"
    )

    appointments = appointment_model.get_patient_appointments(
        data["patient_id"]
    )

    appointment_id = appointments[0]["appointmentId"]

    response = client.get(
        f"/patient/appointments/{appointment_id}/reschedule"
    )

    assert response.status_code == 404


# 8. Patient cannot submit rescheduling without selecting a slot
def test_reschedule_without_slot(client, appointment_data):
    data = appointment_data

    success, message = appointment_model.book_appointment(
        data["patient_id"],
        data["doctor_id"],
        data["slot_id"]
    )

    assert success, message

    appointments = appointment_model.get_patient_appointments(
        data["patient_id"]
    )

    appointment_id = appointments[0]["appointmentId"]

    login_as(
        client,
        data["patient_id"],
        "patient"
    )

    response = client.post(
        f"/patient/appointments/{appointment_id}/reschedule",
        data={}
    )

    assert response.status_code == 200


# 9. Doctor appointments page requires login
def test_doctor_appointments_requires_login(client):
    response = client.get("/doctor/appointments")

    assert response.status_code == 302
    assert "/login" in response.location


# 10. Patient cannot update appointment status as a doctor
def test_patient_cannot_update_appointment_status(
    client,
    appointment_data
):
    login_as(
        client,
        appointment_data["patient_id"],
        "patient"
    )

    response = client.post(
        "/doctor/appointments/1/status",
        data={"status": "confirmed"}
    )

    assert response.status_code == 302


# 11. Doctor cannot update status without login
def test_update_status_requires_login(client):
    response = client.post(
        "/doctor/appointments/1/status",
        data={"status": "confirmed"}
    )

    assert response.status_code == 302
    assert "/login" in response.location