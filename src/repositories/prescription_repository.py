class PrescriptionRepository:
    """Handles database operations for prescriptions and medications."""

    def __init__(self, connection_factory):
        self.connection_factory = connection_factory

    def create_prescription(
        self, patient_id, doctor_id, medications,
        instructions, creation_date
    ):
        db = self.connection_factory()

        try:
            db.execute("BEGIN")

            # Verify doctor, patient, and appointment authorization
            authorized = db.execute(
                """
                SELECT 1
                FROM Users doctor

                JOIN DoctorProfiles dp
                    ON dp.doctorId = doctor.userId

                JOIN PatientProfiles pp
                    ON pp.patientId = ?

                JOIN Users patient
                    ON patient.userId = pp.patientId

                JOIN Appointments a
                    ON a.doctorId = doctor.userId
                    AND a.patientId = patient.userId

                WHERE doctor.userId = ?
                  AND doctor.role = 'doctor'
                  AND doctor.accountStatus = 'active'
                  AND patient.role = 'patient'
                  AND patient.accountStatus = 'active'
                  AND a.status IN (
                      'scheduled',
                      'confirmed',
                      'completed'
                  )

                LIMIT 1
                """,
                (patient_id, doctor_id)
            ).fetchone()

            if not authorized:
                db.rollback()
                return (
                    False,
                    "You are not authorized to prescribe for this patient."
                )

            # Insert prescription
            cursor = db.execute(
                """
                INSERT INTO Prescriptions
                (
                    patientId,
                    doctorId,
                    creationDate,
                    instructions
                )
                VALUES (?, ?, ?, ?)
                """,
                (
                    patient_id,
                    doctor_id,
                    creation_date,
                    instructions
                )
            )

            prescription_id = cursor.lastrowid

            # Insert medication items
            for medication in medications:
                db.execute(
                    """
                    INSERT INTO MedicationItems
                    (
                        prescriptionId,
                        medicationName,
                        dosage,
                        frequency,
                        duration,
                        instructions
                    )
                    VALUES (?, ?, ?, ?, ?, ?)
                    """,
                    (
                        prescription_id,
                        medication["medicationName"].strip(),
                        medication["dosage"].strip(),
                        medication["frequency"].strip(),
                        medication["duration"].strip(),
                        medication.get("instructions") or None
                    )
                )

            db.commit()

            return True, "Prescription created successfully!"

        except Exception:
            db.rollback()
            raise

        finally:
            db.close()

    def get_patient_prescriptions(self, patient_id):
        db = self.connection_factory()

        try:
            return db.execute(
                """
                SELECT
                    Prescriptions.prescriptionId,
                    Prescriptions.creationDate,

                    Prescriptions.instructions
                        AS prescriptionInstructions,

                    Users.fullName AS doctorName,

                    MedicationItems.medicationName,
                    MedicationItems.dosage,
                    MedicationItems.frequency,
                    MedicationItems.duration,

                    MedicationItems.instructions
                        AS medicationInstructions

                FROM Prescriptions

                JOIN Users
                    ON Prescriptions.doctorId = Users.userId

                JOIN MedicationItems
                    ON Prescriptions.prescriptionId =
                       MedicationItems.prescriptionId

                WHERE Prescriptions.patientId = ?

                ORDER BY Prescriptions.creationDate DESC
                """,
                (patient_id,)
            ).fetchall()

        finally:
            db.close()