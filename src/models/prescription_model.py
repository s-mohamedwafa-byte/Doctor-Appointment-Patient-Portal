
from datetime import datetime

from src.database.db import get_db_connection


def create_prescription(patient_id, doctor_id, medications, instructions=None):

    if not medications:
        return False, "At least one medication is required."

    for medication in medications:
        required_fields = [
            medication.get("medicationName"),
            medication.get("dosage"),
            medication.get("frequency"),
            medication.get("duration")
        ]

        if not all(value and str(value).strip() for value in required_fields):
            return False, "Please complete all required medication fields."

    db = get_db_connection()

    try:
        db.execute("BEGIN")

        # Verify that the doctor and patient exist and have the correct roles
        authorized = db.execute(
            """
            SELECT 1
            FROM Users doctor
            JOIN DoctorProfiles dp ON dp.doctorId = doctor.userId
            JOIN PatientProfiles pp ON pp.patientId = ?
            JOIN Users patient ON patient.userId = pp.patientId
            JOIN Appointments a
                ON a.doctorId = doctor.userId
                AND a.patientId = patient.userId
            WHERE doctor.userId = ?
              AND doctor.role = 'doctor'
              AND doctor.accountStatus = 'active'
              AND patient.role = 'patient'
              AND patient.accountStatus = 'active'
            LIMIT 1
            """,
            (patient_id, doctor_id)
        ).fetchone()

        if not authorized:
            db.rollback()
            return False, "You are not authorized to prescribe for this patient."

        creation_date = datetime.now().strftime("%Y-%m-%d")

        cursor = db.execute(
            """
            INSERT INTO Prescriptions
            (patientId, doctorId, creationDate, instructions)
            VALUES (?, ?, ?, ?)
            """,
            (patient_id, doctor_id, creation_date, instructions)
        )

        prescription_id = cursor.lastrowid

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

def get_patient_prescriptions(patient_id):

    db = get_db_connection()

    try:
        prescriptions = db.execute(
            """
            SELECT
                Prescriptions.prescriptionId,
                Prescriptions.creationDate,
                Prescriptions.instructions AS prescriptionInstructions,
                Users.fullName AS doctorName,
                MedicationItems.medicationName,
                MedicationItems.dosage,
                MedicationItems.frequency,
                MedicationItems.duration,
                MedicationItems.instructions AS medicationInstructions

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

        return prescriptions

    finally:
        db.close()
