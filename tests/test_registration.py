
import sqlite3

from werkzeug.security import check_password_hash


def test_registration_and_password_security(client, isolated_database):

    # Register a patient.
    patient_response = client.post(
        "/register",
        data={
            "fullName": "Test Patient",
            "email": "patient@test.com",
            "password": "StrongPass123",
            "phoneNumber": "01000000000",
            "role": "patient"
        }
    )

    assert patient_response.status_code == 302

    # Register a doctor.
    doctor_response = client.post(
        "/register",
        data={
            "fullName": "Test Doctor",
            "email": "doctor@test.com",
            "password": "DoctorPass123",
            "phoneNumber": "01111111111",
            "role": "doctor",
            "specialization": "Cardiology"
        }
    )

    assert doctor_response.status_code == 302

    # Check the database.
    db = sqlite3.connect(str(isolated_database))
    db.row_factory = sqlite3.Row

    patient = db.execute(
        "SELECT * FROM Users WHERE email = ?",
        ("patient@test.com",)
    ).fetchone()

    doctor = db.execute(
        "SELECT * FROM Users WHERE email = ?",
        ("doctor@test.com",)
    ).fetchone()

    patient_profile = db.execute(
        "SELECT * FROM PatientProfiles WHERE patientId = ?",
        (patient["userId"],)
    ).fetchone()

    doctor_profile = db.execute(
        "SELECT * FROM DoctorProfiles WHERE doctorId = ?",
        (doctor["userId"],)
    ).fetchone()

    db.close()

    assert patient["role"] == "patient"
    assert doctor["role"] == "doctor"

    assert check_password_hash(
        patient["passwordHash"],
        "StrongPass123"
    )

    assert patient_profile is not None
    assert doctor_profile["specialization"] == "Cardiology"

    # Duplicate email should be rejected.
    duplicate_response = client.post(
        "/register",
        data={
            "fullName": "Another Patient",
            "email": "patient@test.com",
            "password": "AnotherPass123",
            "phoneNumber": "",
            "role": "patient"
        }
    )

    assert b"already registered" in duplicate_response.data.lower()
