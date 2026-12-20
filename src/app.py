import os

from dotenv import load_dotenv

load_dotenv()

from flask import (
    Flask,
    render_template,
    session,
    redirect,
    url_for,
    flash
)


# =========================
# APPLICATION CONFIGURATIONS
# =========================

class Config:
    SECRET_KEY = os.environ.get(
        "SECRET_KEY",
        "development-secret-key-change-later"
    )

    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    SESSION_COOKIE_SECURE = (
        os.environ.get("SESSION_COOKIE_SECURE", "false").lower()
        in ("true", "1", "yes")
    )


class DevelopmentConfig(Config):
    DEBUG = (
        os.environ.get("FLASK_DEBUG", "false").lower()
        in ("true", "1", "yes")
    )


class TestingConfig(Config):
    TESTING = True
    DEBUG = False
    SECRET_KEY = "test-only-secret-key"

class ProductionConfig(Config):
    DEBUG = False


CONFIGURATIONS = {
    "development": DevelopmentConfig,
    "testing": TestingConfig,
    "production": ProductionConfig
}


# =========================
# APPLICATION FACTORY
# =========================

def create_app(config_name="development", test_config=None):
    """
    Create and configure a Flask application.

    Args:
        config_name: development, testing, or production.
        test_config: Optional dictionary for custom configuration.

    Returns:
        Configured Flask application.
    """

    if config_name not in CONFIGURATIONS:
        raise ValueError(
            f"Unknown configuration: {config_name}"
        )

    app = Flask(
        __name__,
        template_folder="views/templates",
        static_folder="views/static"
    )

    # Load selected configuration
    app.config.from_object(CONFIGURATIONS[config_name])

    # Allow custom configuration overrides
    if test_config:
        app.config.update(test_config)

    # =========================
    # REGISTER BLUEPRINTS
    # =========================

    from src.controllers.appointment_controller import appointment
    from src.controllers.doctor_controller import doctor
    from src.controllers.auth_controller import auth
    from src.controllers.medical_history_controller import medical_history
    from src.controllers.prescription_controller import prescription
    from src.controllers.patient_prescription_controller import patient_prescription
    from src.controllers.admin_controller import admin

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

    return app


# =========================
# BACKWARD COMPATIBILITY
# =========================

# Keeps existing imports working:
# from src.app import app

app = create_app()


# =========================
# RUN APPLICATION
# =========================

if __name__ == "__main__":
    app.run(debug=app.config.get("DEBUG", False))