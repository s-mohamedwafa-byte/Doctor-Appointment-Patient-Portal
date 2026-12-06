
import os
from flask import Flask, render_template, session, redirect, url_for, flash
from src.controllers.appointment_controller import appointment
from src.controllers.doctor_controller import doctor
from src.controllers.auth_controller import auth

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


@app.route("/")
def home():
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)
