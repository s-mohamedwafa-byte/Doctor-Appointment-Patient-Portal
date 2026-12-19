
from datetime import datetime

from src.database.db import get_db_connection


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

    db = get_db_connection()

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

        creation_date = datetime.now().strftime("%Y-%m-%d")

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


# =========================
# GET PATIENT PRESCRIPTIONS
# =========================

def get_patient_prescriptions(patient_id):

    db = get_db_connection()

    try:

        prescriptions = db.execute(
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

        return prescriptions

    finally:

        db.close()
