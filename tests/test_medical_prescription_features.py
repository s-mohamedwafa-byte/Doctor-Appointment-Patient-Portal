import pytest
from flask import Flask

from src.controllers import (
    medical_history_controller,
    prescription_controller,
    patient_prescription_controller,
)


@pytest.fixture
def app():
    app = Flask(__name__)
    app.secret_key = "test-secret"

    # Register the three application blueprints.
    app.register_blueprint(medical_history_controller.medical_history)
    app.register_blueprint(prescription_controller.prescription)
    app.register_blueprint(patient_prescription_controller.patient_prescription)

    # Dummy endpoints required by redirects.
    @app.route("/login", endpoint="auth.login")
    def login():
        return "Login"

    @app.route("/", endpoint="home")
    def home():
        return "Home"

    @app.route("/doctor/appointments", endpoint="appointment.doctor_appointments")
    def doctor_appointments():
        return "Doctor appointments"

    return app


@pytest.fixture
def client(app):
    return app.test_client()


def login_as(client, user_id, role):
    with client.session_transaction() as session:
        session["user_id"] = user_id
        session["user_role"] = role


# ---------------- MEDICAL HISTORY ----------------

def test_patient_medical_history_requires_login(client):
    response = client.get("/patient/medical-history")
    assert response.status_code == 302
    assert "/login" in response.location


def test_patient_medical_history_rejects_doctor(client):
    login_as(client, 10, "doctor")

    response = client.get("/patient/medical-history")

    assert response.status_code == 302
    assert response.location == "/"


def test_patient_can_view_medical_history(client, monkeypatch):
    login_as(client, 10, "patient")

    expected_history = [{"details": "Test medical record"}]

    monkeypatch.setattr(
        medical_history_controller,
        "get_patient_medical_history",
        lambda patient_id: expected_history,
    )

    monkeypatch.setattr(
        medical_history_controller,
        "render_template",
        lambda template, **kwargs: (
            f"{template}:{kwargs['history']}"
        ),
    )

    response = client.get("/patient/medical-history")

    assert response.status_code == 200
    assert "Test medical record" in response.get_data(as_text=True)


def test_doctor_medical_history_requires_login(client):
    response = client.get("/doctor/patients/20/medical-history")

    assert response.status_code == 302
    assert "/login" in response.location


def test_doctor_medical_history_rejects_patient(client):
    login_as(client, 10, "patient")

    response = client.get("/doctor/patients/20/medical-history")

    assert response.status_code == 302
    assert response.location == "/"


def test_doctor_cannot_view_unrelated_patient_history(client, monkeypatch):
    login_as(client, 10, "doctor")

    class FakeDB:
        def execute(self, query, params):
            return self

        def fetchone(self):
            return None

        def close(self):
            pass

    monkeypatch.setattr(
        medical_history_controller,
        "get_db_connection",
        lambda: FakeDB(),
    )

    response = client.get("/doctor/patients/20/medical-history")

    assert response.status_code == 302
    assert "/doctor/appointments" in response.location


def test_authorized_doctor_can_view_patient_history(client, monkeypatch):
    login_as(client, 10, "doctor")

    class FakeDB:
        def execute(self, query, params):
            return self

        def fetchone(self):
            return (1,)

        def close(self):
            pass

    expected_history = [{"details": "Authorized record"}]

    monkeypatch.setattr(
        medical_history_controller,
        "get_db_connection",
        lambda: FakeDB(),
    )

    monkeypatch.setattr(
        medical_history_controller,
        "get_patient_medical_history",
        lambda patient_id: expected_history,
    )

    monkeypatch.setattr(
        medical_history_controller,
        "render_template",
        lambda template, **kwargs: str(kwargs["history"]),
    )

    response = client.get("/doctor/patients/20/medical-history")

    assert response.status_code == 200
    assert "Authorized record" in response.get_data(as_text=True)


# ---------------- DOCTOR PRESCRIPTIONS ----------------

def test_new_prescription_requires_login(client):
    response = client.get("/doctor/patients/20/prescriptions/new")

    assert response.status_code == 302
    assert "/login" in response.location


def test_new_prescription_rejects_patient(client):
    login_as(client, 10, "patient")

    response = client.get("/doctor/patients/20/prescriptions/new")

    assert response.status_code == 302
    assert response.location == "/"


def test_doctor_can_open_new_prescription_page(client, monkeypatch):
    login_as(client, 10, "doctor")

    monkeypatch.setattr(
        prescription_controller,
        "render_template",
        lambda template, **kwargs: f"{template}:{kwargs['patient_id']}",
    )

    response = client.get("/doctor/patients/20/prescriptions/new")

    assert response.status_code == 200
    assert "20" in response.get_data(as_text=True)


def test_successful_prescription_creation(client, monkeypatch):
    login_as(client, 10, "doctor")

    captured = {}

    def fake_create_prescription(**kwargs):
        captured.update(kwargs)
        return True, "Prescription created successfully!"

    monkeypatch.setattr(
        prescription_controller,
        "create_prescription",
        fake_create_prescription,
    )

    response = client.post(
        "/doctor/patients/20/prescriptions/new",
        data={
            "medicationName": "Medicine A",
            "dosage": "500 mg",
            "frequency": "Twice daily",
            "duration": "7 days",
            "medicationInstructions": "After meals",
            "instructions": "General instructions",
        },
    )

    assert response.status_code == 302
    assert captured["patient_id"] == 20
    assert captured["doctor_id"] == 10
    assert captured["medications"][0]["medicationName"] == "Medicine A"
    assert captured["instructions"] == "General instructions"


def test_failed_prescription_creation(client, monkeypatch):
    login_as(client, 10, "doctor")

    monkeypatch.setattr(
        prescription_controller,
        "create_prescription",
        lambda **kwargs: (
            False,
            "You are not authorized to prescribe for this patient.",
        ),
    )

    monkeypatch.setattr(
        prescription_controller,
        "render_template",
        lambda template, **kwargs: "Prescription form",
    )

    response = client.post(
        "/doctor/patients/20/prescriptions/new",
        data={
            "medicationName": "Medicine A",
            "dosage": "500 mg",
            "frequency": "Twice daily",
            "duration": "7 days",
        },
    )

    assert response.status_code == 200
    assert "Prescription form" in response.get_data(as_text=True)


# ---------------- PATIENT PRESCRIPTIONS ----------------

def test_patient_prescriptions_requires_login(client):
    response = client.get("/patient/prescriptions")

    assert response.status_code == 302
    assert "/login" in response.location


def test_patient_prescriptions_rejects_doctor(client):
    login_as(client, 10, "doctor")

    response = client.get("/patient/prescriptions")

    assert response.status_code == 302
    assert response.location == "/"


def test_patient_can_view_prescriptions(client, monkeypatch):
    login_as(client, 20, "patient")

    expected_prescriptions = [
        {"medicationName": "Medicine A"}
    ]

    monkeypatch.setattr(
        patient_prescription_controller,
        "get_patient_prescriptions",
        lambda patient_id: expected_prescriptions,
    )

    monkeypatch.setattr(
        patient_prescription_controller,
        "render_template",
        lambda template, **kwargs: str(kwargs["prescriptions"]),
    )

    response = client.get("/patient/prescriptions")

    assert response.status_code == 200
    assert "Medicine A" in response.get_data(as_text=True)