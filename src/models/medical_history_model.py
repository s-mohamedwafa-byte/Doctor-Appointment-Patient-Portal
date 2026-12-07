
from src.database.db import get_db_connection


def get_patient_medical_history(patient_id):
    db = get_db_connection()

    try:
        history = db.execute(
            """
            SELECT
                historyId,
                patientId,
                recordedAt,
                details
            FROM MedicalHistoryEntries
            WHERE patientId = ?
            ORDER BY recordedAt DESC
            """,
            (patient_id,)
        ).fetchall()

        return history

    finally:
        db.close()
