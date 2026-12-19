
import sqlite3

from src.models.user_model import create_user


def test_patient_profile_access_and_update(client, isolated_database):

    # Create a patient.
    success, _ = create_user(
        "Original Patient",
        "profile@test.com",
        "StrongPass123",
        "01000000000"
    )

    assert success is True

    db = sqlite3.connect(str(isolated_database))
    db.row_factory = sqlite3.Row

    user = db.execute(
        "SELECT userId FROM Users WHERE email = ?",
        ("profile@test.com",)
    ).fetchone()

    patient_id = user["userId"]
    db.close()

    # Unauthenticated access must be rejected.
    response = client.get("/profile")

    assert response.status_code == 302
    assert "/login" in response.location

    # Simulate an authenticated patient session.
    with client.session_transaction() as session:
        session["user_id"] = patient_id
        session["user_role"] = "patient"
        session["user_name"] = "Original Patient"

    # Patient can view their profile.
    response = client.get("/profile")

    assert response.status_code == 200

    # Update the patient's profile.
    response = client.post(
        "/profile",
        data={
            "fullName": "Updated Patient",
            "phoneNumber": "01234567890",
            "dateOfBirth": "1999-10-10",
            "address": "Cairo, Egypt"
        }
    )

    assert response.status_code == 200

    # Verify the update in the test database.
    db = sqlite3.connect(str(isolated_database))
    db.row_factory = sqlite3.Row

    updated = db.execute(
        """
        SELECT Users.fullName,
               Users.phoneNumber,
               PatientProfiles.dateOfBirth,
               PatientProfiles.address
        FROM Users
        JOIN PatientProfiles
          ON Users.userId = PatientProfiles.patientId
        WHERE Users.userId = ?
        """,
        (patient_id,)
    ).fetchone()

    db.close()

    assert updated["fullName"] == "Updated Patient"
    assert updated["phoneNumber"] == "01234567890"
    assert updated["dateOfBirth"] == "1999-10-10"
    assert updated["address"] == "Cairo, Egypt"

    with client.session_transaction() as session:
        assert session["user_name"] == "Updated Patient"
