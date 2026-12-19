import sqlite3
from datetime import date, timedelta


def create_doctor(database_path, name, email, specialization,
                  description, status="active"):
    connection = sqlite3.connect(str(database_path))

    cursor = connection.execute("""
        INSERT INTO Users (
            fullName, email, passwordHash,
            phoneNumber, role, accountStatus
        )
        VALUES (?, ?, ?, ?, 'doctor', ?)
    """, (
        name, email, "test_password_hash",
        "01012345678", status
    ))

    doctor_id = cursor.lastrowid

    connection.execute("""
        INSERT INTO DoctorProfiles (
            doctorId, specialization, description
        )
        VALUES (?, ?, ?)
    """, (doctor_id, specialization, description))

    connection.commit()
    connection.close()

    return doctor_id


def test_browse_doctors(client, isolated_database):
    create_doctor(
        isolated_database,
        "Dr. Ahmed",
        "ahmed@test.com",
        "Cardiology",
        "Heart specialist"
    )

    response = client.get("/doctors")

    assert response.status_code == 200
    assert b"Dr. Ahmed" in response.data
    assert b"Cardiology" in response.data


def test_search_doctors(client, isolated_database):
    create_doctor(
        isolated_database,
        "Dr. Ahmed",
        "ahmed@test.com",
        "Cardiology",
        "Heart specialist"
    )

    create_doctor(
        isolated_database,
        "Dr. Sara",
        "sara@test.com",
        "Dermatology",
        "Skin specialist"
    )

    response = client.get("/doctors?search=Cardiology")

    assert response.status_code == 200
    assert b"Dr. Ahmed" in response.data
    assert b"Dr. Sara" not in response.data


def test_doctor_details(client, isolated_database):
    doctor_id = create_doctor(
        isolated_database,
        "Dr. Ahmed",
        "ahmed@test.com",
        "Cardiology",
        "Heart specialist"
    )

    response = client.get(f"/doctors/{doctor_id}")

    assert response.status_code == 200
    assert b"Dr. Ahmed" in response.data
    assert b"Cardiology" in response.data
    assert b"Heart specialist" in response.data


def test_doctor_not_found(client):
    response = client.get("/doctors/9999")

    assert response.status_code == 404


def test_doctor_available_slots(client, isolated_database):
    doctor_id = create_doctor(
        isolated_database,
        "Dr. Ahmed",
        "ahmed@test.com",
        "Cardiology",
        "Heart specialist"
    )

    tomorrow = (date.today() + timedelta(days=1)).isoformat()

    connection = sqlite3.connect(str(isolated_database))

    connection.execute("""
        INSERT INTO AvailabilitySlots (
            doctorId, date, startTime, endTime, isAvailable
        )
        VALUES (?, ?, '10:00', '10:30', 1)
    """, (doctor_id, tomorrow))

    connection.commit()
    connection.close()

    response = client.get(
        f"/doctors/{doctor_id}/availability"
    )

    assert response.status_code == 200
    assert b"10:00" in response.data
    assert b"10:30" in response.data


def test_doctor_without_available_slots(client, isolated_database):
    doctor_id = create_doctor(
        isolated_database,
        "Dr. Ahmed",
        "ahmed@test.com",
        "Cardiology",
        "Heart specialist"
    )

    response = client.get(
        f"/doctors/{doctor_id}/availability"
    )

    assert response.status_code == 200
    assert b"No Available Slots" in response.data