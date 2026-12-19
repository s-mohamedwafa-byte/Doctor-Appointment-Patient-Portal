from datetime import date, timedelta


def login_as(client, user_id, role):
    with client.session_transaction() as session:
        session["user_id"] = user_id
        session["user_role"] = role


# 1. Unauthenticated users cannot manage availability
def test_manage_availability_requires_login(client, appointment_data):
    response = client.get(
        f"/doctors/{appointment_data['doctor_id']}/manage-availability"
    )

    assert response.status_code == 302
    assert "/login" in response.location


# 2. Patients cannot manage doctor availability
def test_patient_cannot_manage_availability(client, appointment_data):
    login_as(client, appointment_data["patient_id"], "patient")

    response = client.get(
        f"/doctors/{appointment_data['doctor_id']}/manage-availability"
    )

    assert response.status_code == 302


# 3. A doctor cannot manage another doctor's availability
def test_doctor_cannot_manage_another_profile(client, appointment_data):
    login_as(client, appointment_data["another_doctor_id"], "doctor")

    response = client.get(
        f"/doctors/{appointment_data['doctor_id']}/manage-availability"
    )

    assert response.status_code == 302


# 4. Doctor can open their own availability management page
def test_doctor_can_open_own_availability(client, appointment_data):
    login_as(client, appointment_data["doctor_id"], "doctor")

    response = client.get(
        f"/doctors/{appointment_data['doctor_id']}/manage-availability"
    )

    assert response.status_code == 200


# 5. Invalid date is rejected
def test_manage_availability_invalid_date(client, appointment_data):
    doctor_id = appointment_data["doctor_id"]
    login_as(client, doctor_id, "doctor")

    response = client.post(
        f"/doctors/{doctor_id}/manage-availability",
        data={
            "date": "invalid-date",
            "startTime": "10:00",
            "endTime": "10:30"
        }
    )

    assert response.status_code == 200


# 6. Past date is rejected
def test_manage_availability_past_date(client, appointment_data):
    doctor_id = appointment_data["doctor_id"]
    login_as(client, doctor_id, "doctor")

    yesterday = (date.today() - timedelta(days=1)).isoformat()

    response = client.post(
        f"/doctors/{doctor_id}/manage-availability",
        data={
            "date": yesterday,
            "startTime": "10:00",
            "endTime": "10:30"
        }
    )

    assert response.status_code == 200
    assert b"Date cannot be in the past" in response.data


# 7. Invalid time format is rejected
def test_manage_availability_invalid_time(client, appointment_data):
    doctor_id = appointment_data["doctor_id"]
    login_as(client, doctor_id, "doctor")

    future_date = (date.today() + timedelta(days=10)).isoformat()

    response = client.post(
        f"/doctors/{doctor_id}/manage-availability",
        data={
            "date": future_date,
            "startTime": "invalid",
            "endTime": "10:30"
        }
    )

    assert response.status_code == 200


# 8. End time must be after start time
def test_manage_availability_invalid_time_range(client, appointment_data):
    doctor_id = appointment_data["doctor_id"]
    login_as(client, doctor_id, "doctor")

    future_date = (date.today() + timedelta(days=10)).isoformat()

    response = client.post(
        f"/doctors/{doctor_id}/manage-availability",
        data={
            "date": future_date,
            "startTime": "11:00",
            "endTime": "10:00"
        }
    )

    assert response.status_code == 200
    assert b"End time must be after start time" in response.data


# 9. Doctor can add a valid availability slot
def test_doctor_can_add_valid_availability(client, appointment_data):
    doctor_id = appointment_data["doctor_id"]
    login_as(client, doctor_id, "doctor")

    future_date = (date.today() + timedelta(days=14)).isoformat()

    response = client.post(
        f"/doctors/{doctor_id}/manage-availability",
        data={
            "date": future_date,
            "startTime": "15:00",
            "endTime": "15:30"
        }
    )

    assert response.status_code == 200
    assert b"success" in response.data.lower()


# 10. Invalid availability value is rejected
def test_toggle_invalid_availability_value(client, appointment_data):
    doctor_id = appointment_data["doctor_id"]
    slot_id = appointment_data["slot_id"]

    login_as(client, doctor_id, "doctor")

    response = client.post(
        f"/doctors/{doctor_id}/slots/{slot_id}/availability",
        data={"isAvailable": "invalid"}
    )

    assert response.status_code == 400


# 11. Nonexistent slot cannot be updated
def test_toggle_nonexistent_slot(client, appointment_data):
    doctor_id = appointment_data["doctor_id"]

    login_as(client, doctor_id, "doctor")

    response = client.post(
        f"/doctors/{doctor_id}/slots/99999/availability",
        data={"isAvailable": "0"}
    )

    assert response.status_code == 404


# 12. Doctor can update their own slot availability
def test_doctor_can_toggle_own_slot(client, appointment_data):
    doctor_id = appointment_data["doctor_id"]
    slot_id = appointment_data["slot_id"]

    login_as(client, doctor_id, "doctor")

    response = client.post(
        f"/doctors/{doctor_id}/slots/{slot_id}/availability",
        data={"isAvailable": "0"}
    )

    assert response.status_code == 302


# 13. Another doctor cannot update a slot they do not own
def test_doctor_cannot_toggle_another_doctors_slot(
    client,
    appointment_data
):
    another_doctor_id = appointment_data["another_doctor_id"]
    slot_id = appointment_data["slot_id"]

    login_as(client, another_doctor_id, "doctor")

    response = client.post(
        f"/doctors/{another_doctor_id}/slots/{slot_id}/availability",
        data={"isAvailable": "0"}
    )

    assert response.status_code == 404