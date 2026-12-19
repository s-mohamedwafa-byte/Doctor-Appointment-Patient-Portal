
import os

from dotenv import load_dotenv

# Load environment variables before importing controllers and models.
# This ensures database configuration is available during imports.
load_dotenv()

from flask import (
    Flask,
    render_template,
    session,
    redirect,
    url_for,
    flash
)

from src.controllers.appointment_controller import appointment
from src.controllers.doctor_controller import doctor
from src.controllers.auth_controller import auth
from src.controllers.medical_history_controller import medical_history
from src.controllers.prescription_controller import prescription
from src.controllers.patient_prescription_controller import patient_prescription
from src.controllers.admin_controller import admin


# =========================
# FLASK APPLICATION
# =========================

app = Flask(
    __name__,
    template_folder="views/templates",
    static_folder="views/static"
)


# =========================
# APPLICATION CONFIGURATION
# =========================

app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY",
    "development-secret-key-change-later"
)

app.config["SESSION_COOKIE_HTTPONLY"] = True

app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

app.config["SESSION_COOKIE_SECURE"] = (
    os.environ.get("SESSION_COOKIE_SECURE", "false").lower()
    in ("true", "1", "yes")
)


# =========================
# REGISTER BLUEPRINTS
# =========================

app.register_blueprint(auth)
app.register_blueprint(doctor)
app.register_blueprint(appointment)
app.register_blueprint(medical_history)
app.register_blueprint(prescription)
app.register_blueprint(patient_prescription)
app.register_blueprint(admin)


# =========================
# HOME PAGE
# =========================

@app.route("/")
def home():

    role = session.get("user_role")

    if role == "admin":
        return redirect(url_for("admin.dashboard"))

    elif role == "patient":
        return redirect(url_for("patient_dashboard"))

    elif role == "doctor":
        return redirect(url_for("doctor_dashboard"))

    return render_template("index.html")


# =========================
# PATIENT DASHBOARD
# =========================

@app.route("/patient/dashboard")
def patient_dashboard():

    if "user_id" not in session:
        flash("Please login first.", "error")
        return redirect(url_for("auth.login"))

    if session.get("user_role") != "patient":
        flash("Access denied. Patients only.", "error")
        return redirect(url_for("home"))

    return render_template("patient_dashboard.html")


# =========================
# DOCTOR DASHBOARD
# =========================

@app.route("/doctor/dashboard")
def doctor_dashboard():

    if "user_id" not in session:
        flash("Please login first.", "error")
        return redirect(url_for("auth.login"))

    if session.get("user_role") != "doctor":
        flash("Access denied. Doctors only.", "error")
        return redirect(url_for("home"))

    return render_template(
        "doctor_dashboard.html",
        doctor_id=session["user_id"]
    )


# =========================
# RUN APPLICATION
# =========================

if __name__ == "__main__":

    debug_mode = (
        os.environ.get("FLASK_DEBUG", "false").lower()
        in ("true", "1", "yes")
    )

    app.run(debug=debug_mode)
