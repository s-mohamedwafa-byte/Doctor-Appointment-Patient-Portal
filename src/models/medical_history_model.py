from src.database.db import get_db_connection
from src.repositories.medical_history_repository import MedicalHistoryRepository


def get_medical_history_repository():
    return MedicalHistoryRepository(get_db_connection)


def get_patient_medical_history(patient_id):
    repository = get_medical_history_repository()

    return repository.get_patient_medical_history(patient_id)