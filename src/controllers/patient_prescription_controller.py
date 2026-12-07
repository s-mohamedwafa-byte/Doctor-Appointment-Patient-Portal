
from flask import Blueprint, render_template, redirect, url_for, flash, session

from src.models.prescription_model import get_patient_prescriptions


patient_prescription = Blueprint(
    "patient_prescription",
    __name__
)


@patient_prescription.route("/patient/prescriptions")
def view_prescriptions():

    if "user_id" not in session:
        flash("Please login first.", "error")
        return redirect(url_for("auth.login"))

    if session.get("user_role") != "patient":
        flash("Access denied. Patients only.", "error")
        return redirect(url_for("home"))

    patient_id = session["user_id"]

    prescriptions = get_patient_prescriptions(patient_id)

    return render_template(
        "patient_prescriptions.html",
        prescriptions=prescriptions
    )
