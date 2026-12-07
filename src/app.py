
import os
from flask import Flask, render_template, session, redirect, url_for, flash

from src.controllers.appointment_controller import appointment
from src.controllers.doctor_controller import doctor
from src.controllers.auth_controller import auth
from src.controllers.medical_history_controller import medical_history
from src.controllers.prescription_controller import prescription
from src.controllers.patient_prescription_controller import patient_prescription
from src.controllers.admin_controller import admin

app = Flask(
    __name__,
    template_folder="views/templates",
    static_folder="views/static"
)

app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY",
    "development-secret-key-change-later"
)

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

app.register_blueprint(auth)
app.register_blueprint(doctor)
app.register_blueprint(appointment)
app.register_blueprint(medical_history)
app.register_blueprint(prescription)
app.register_blueprint(patient_prescription)
app.register_blueprint(admin)

@app.route("/")
def home():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)
