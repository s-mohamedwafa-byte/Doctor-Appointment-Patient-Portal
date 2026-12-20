from datetime import datetime

from src.database.db import get_db_connection
from src.repositories.prescription_repository import PrescriptionRepository


def get_prescription_repository():
    return PrescriptionRepository(get_db_connection)


# =========================
# CREATE PRESCRIPTION
# =========================

def create_prescription(
    patient_id,
    doctor_id,
    medications,
    instructions=None
):

    # Validate IDs
    if not patient_id or not doctor_id:
        return False, "Invalid patient or doctor."

    # Validate medication list
    if not isinstance(medications, list) or not medications:
        return False, "At least one medication is required."

    # Validate medication information
    for medication in medications:

        if not isinstance(medication, dict):
            return False, "Invalid medication information."

        required_fields = [
            "medicationName",
            "dosage",
            "frequency",
            "duration"
        ]

        for field in required_fields:

            value = medication.get(field)

            if not value or not str(value).strip():
                return False, "Please complete all required medication fields."

    creation_date = datetime.now().strftime("%Y-%m-%d")

    return get_prescription_repository().create_prescription(
        patient_id,
        doctor_id,
        medications,
        instructions,
        creation_date
    )


# =========================
# GET PATIENT PRESCRIPTIONS
# =========================

def get_patient_prescriptions(patient_id):

    return get_prescription_repository().get_patient_prescriptions(
        patient_id
    )