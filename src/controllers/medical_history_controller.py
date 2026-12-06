
from flask import Blueprint, render_template, redirect, url_for, flash, session

from src.models.medical_history_model import get_patient_medical_history
from src.database.db import get_db_connection

medical_history = Blueprint("medical_history", __name__)


@medical_history.route("/patient/medical-history")
def patient_medical_history():
    if "user_id" not in session:
        flash("Please login first.", "error")
        return redirect(url_for("auth.login"))

    if session.get("user_role") != "patient":
        flash("Access denied. Patients only.", "error")
        return redirect(url_for("home"))

    patient_id = session["user_id"]
    history = get_patient_medical_history(patient_id)

    return render_template(
        "medical_history.html",
        history=history
    )


@medical_history.route("/doctor/patients/<int:patient_id>/medical-history")
def doctor_patient_medical_history(patient_id):
    if "user_id" not in session:
        flash("Please login first.", "error")
        return redirect(url_for("auth.login"))

    if session.get("user_role") != "doctor":
        flash("Access denied. Doctors only.", "error")
        return redirect(url_for("home"))

    doctor_id = session["user_id"]

    db = get_db_connection()

    try:
        authorized = db.execute(
            """
            SELECT 1
            FROM Appointments
            WHERE doctorId = ?
              AND patientId = ?
            LIMIT 1
            """,
            (doctor_id, patient_id)
        ).fetchone()

    finally:
        db.close()

    if not authorized:
        flash("You are not authorized to view this patient's history.", "error")
        return redirect(url_for("appointment.doctor_appointments"))

    history = get_patient_medical_history(patient_id)

    return render_template(
        "medical_history.html",
        history=history
    )
