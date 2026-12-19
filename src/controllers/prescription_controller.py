
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, session
)

from src.models.prescription_model import create_prescription


prescription = Blueprint("prescription", __name__)


# =========================
# CREATE NEW PRESCRIPTION
# =========================

@prescription.route(
    "/doctor/patients/<int:patient_id>/prescriptions/new",
    methods=["GET", "POST"]
)
def new_prescription(patient_id):

    # Check login
    if "user_id" not in session:
        flash("Please login first.", "error")
        return redirect(url_for("auth.login"))

    # Only doctors can create prescriptions
    if session.get("user_role") != "doctor":
        flash("Access denied. Doctors only.", "error")
        return redirect(url_for("home"))

    # Validate patient ID
    if patient_id <= 0:
        flash("Invalid patient ID.", "error")
        return redirect(url_for("doctor_dashboard"))

    if request.method == "POST":

        medication = {
            "medicationName": request.form.get(
                "medicationName", ""
            ).strip(),

            "dosage": request.form.get(
                "dosage", ""
            ).strip(),

            "frequency": request.form.get(
                "frequency", ""
            ).strip(),

            "duration": request.form.get(
                "duration", ""
            ).strip(),

            "instructions": request.form.get(
                "medicationInstructions", ""
            ).strip()
        }

        general_instructions = request.form.get(
            "instructions", ""
        ).strip()

        # Validate required medication fields
        required_fields = [
            medication["medicationName"],
            medication["dosage"],
            medication["frequency"],
            medication["duration"]
        ]

        if not all(required_fields):

            flash(
                "Please fill in all required medication fields.",
                "error"
            )

            return render_template(
                "new_prescription.html",
                patient_id=patient_id
            )

        # Create prescription
        success, message = create_prescription(
            patient_id=patient_id,
            doctor_id=session["user_id"],
            medications=[medication],
            instructions=general_instructions or None
        )

        flash(
            message,
            "success" if success else "error"
        )

        if success:
            return redirect(
                url_for(
                    "prescription.new_prescription",
                    patient_id=patient_id
                )
            )

    return render_template(
        "new_prescription.html",
        patient_id=patient_id
    )
