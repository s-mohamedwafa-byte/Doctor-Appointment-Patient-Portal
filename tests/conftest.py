import sqlite3
import sys
from pathlib import Path
from datetime import date, timedelta

import pytest


# =========================
# PROJECT PATH
# =========================

PROJECT_ROOT = Path(__file__).resolve().parents[1]

sys.path.insert(0, str(PROJECT_ROOT))


# =========================
# IMPORT MODELS
# =========================

from src.models import (
    user_model,
    doctor_model,
    appointment_model
)


# =========================
# ISOLATED DATABASE FIXTURE
# =========================

@pytest.fixture
def isolated_database(tmp_path, monkeypatch):

    database_path = tmp_path / "test_portal.db"

    schema_path = (
        PROJECT_ROOT / "src" / "database" / "schema.sql"
    )

    connection = sqlite3.connect(str(database_path))
    connection.execute("PRAGMA foreign_keys = ON")

    with open(schema_path, "r", encoding="utf-8") as schema_file:
        connection.executescript(schema_file.read())

    connection.close()

    def get_test_connection():

        db = sqlite3.connect(str(database_path))
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")

        return db

    # Redirect model database connections to the test database
    monkeypatch.setattr(
        user_model,
        "get_db_connection",
        get_test_connection
    )

    monkeypatch.setattr(
        doctor_model,
        "get_db_connection",
        get_test_connection
    )

    monkeypatch.setattr(
        appointment_model,
        "get_db_connection",
        get_test_connection
    )

    return database_path


# =========================
# FLASK TEST CLIENT FIXTURE
# =========================

@pytest.fixture
def client(isolated_database):

    from src.app import app

    app.config.update(
        TESTING=True,
        SECRET_KEY="test-only-secret-key"
    )

    with app.test_client() as test_client:
        yield test_client


# =========================
# APPOINTMENT TEST DATA
# =========================

@pytest.fixture
def appointment_data(isolated_database):

    from src.models.user_model import create_user

    connection = sqlite3.connect(str(isolated_database))
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")

    try:

        # Create patient
        success, message = create_user(
            "Test Patient",
            "patient@test.com",
            "password123",
            "01000000001",
            role="patient"
        )
        assert success, message

        # Create another patient
        success, message = create_user(
            "Another Patient",
            "another@test.com",
            "password123",
            "01000000002",
            role="patient"
        )
        assert success, message

        # Create doctor
        success, message = create_user(
            "Test Doctor",
            "doctor@test.com",
            "password123",
            "01000000003",
            role="doctor",
            specialization="Cardiology"
        )
        assert success, message

        # Create another doctor
        success, message = create_user(
            "Another Doctor",
            "anotherdoctor@test.com",
            "password123",
            "01000000004",
            role="doctor",
            specialization="Dentistry"
        )
        assert success, message

        # Get patient ID
        patient_id = connection.execute(
            """
            SELECT userId
            FROM Users
            WHERE email = ?
            """,
            ("patient@test.com",)
        ).fetchone()["userId"]

        # Get another patient ID
        another_patient_id = connection.execute(
            """
            SELECT userId
            FROM Users
            WHERE email = ?
            """,
            ("another@test.com",)
        ).fetchone()["userId"]

        # Get doctor ID
        doctor_id = connection.execute(
            """
            SELECT userId
            FROM Users
            WHERE email = ?
            """,
            ("doctor@test.com",)
        ).fetchone()["userId"]

        # Get another doctor ID
        another_doctor_id = connection.execute(
            """
            SELECT userId
            FROM Users
            WHERE email = ?
            """,
            ("anotherdoctor@test.com",)
        ).fetchone()["userId"]

        # Create future availability slots
        future_date = (
            date.today() + timedelta(days=10)
        ).isoformat()

        cursor = connection.execute(
            """
            INSERT INTO AvailabilitySlots
            (doctorId, date, startTime, endTime, isAvailable)
            VALUES (?, ?, '10:00', '10:30', 1)
            """,
            (doctor_id, future_date)
        )

        slot_id = cursor.lastrowid

        cursor = connection.execute(
            """
            INSERT INTO AvailabilitySlots
            (doctorId, date, startTime, endTime, isAvailable)
            VALUES (?, ?, '11:00', '11:30', 1)
            """,
            (doctor_id, future_date)
        )

        second_slot_id = cursor.lastrowid

        connection.commit()

        return {
            "patient_id": patient_id,
            "another_patient_id": another_patient_id,
            "doctor_id": doctor_id,
            "another_doctor_id": another_doctor_id,
            "slot_id": slot_id,
            "second_slot_id": second_slot_id
        }

    finally:
        connection.close()