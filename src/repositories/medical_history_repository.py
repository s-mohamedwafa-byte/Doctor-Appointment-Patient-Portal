class MedicalHistoryRepository:
    """Handles database operations for patient medical history."""

    def __init__(self, connection_factory):
        self.connection_factory = connection_factory

    def get_patient_medical_history(self, patient_id):
        db = self.connection_factory()

        try:
            return db.execute(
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

        finally:
            db.close()