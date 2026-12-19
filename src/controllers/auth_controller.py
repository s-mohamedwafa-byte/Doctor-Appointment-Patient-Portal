from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, session
)

from src.models.user_model import (
    create_user,
    authenticate_user,
    get_patient_profile,
    update_patient_profile
)

auth = Blueprint("auth", __name__)


# =========================
# REGISTER
# =========================

@auth.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        full_name = request.form.get("fullName", "").strip()
        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")
        phone_number = request.form.get("phoneNumber", "").strip()

        role = request.form.get("role", "patient").strip().lower()

        specialization = request.form.get(
            "specialization", ""
        ).strip()

        success, message = create_user(
            full_name,
            email,
            password,
            phone_number,
            role,
            specialization
        )

        if success:
            flash(message, "success")
            return redirect(url_for("auth.login"))

        flash(message, "error")

    return render_template("register.html")


# =========================
# LOGIN
# =========================

@auth.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        user, message = authenticate_user(email, password)

        if user:

            session.clear()

            session["user_id"] = user["userId"]
            session["user_role"] = user["role"]
            session["user_name"] = user["fullName"]

            flash(message, "success")

            if user["role"] == "patient":
                return redirect(url_for("patient_dashboard"))

            elif user["role"] == "doctor":
                return redirect(url_for("doctor_dashboard"))

            elif user["role"] == "admin":
                return redirect(url_for("admin.dashboard"))

        flash(message, "error")

    return render_template("login.html")


# =========================
# LOGOUT
# =========================

@auth.route("/logout", methods=["POST"])
def logout():

    session.clear()

    flash(
        "You have been logged out successfully.",
        "success"
    )

    return redirect(url_for("auth.login"))


# =========================
# PATIENT PROFILE
# =========================

@auth.route("/profile", methods=["GET", "POST"])
def profile():

    if "user_id" not in session:

        flash("Please login first.", "error")

        return redirect(url_for("auth.login"))

    if session.get("user_role") != "patient":

        flash("Access denied. Patients only.", "error")

        return redirect(url_for("home"))

    user_id = session["user_id"]

    if request.method == "POST":

        full_name = request.form.get("fullName", "").strip()
        phone_number = request.form.get("phoneNumber", "").strip()
        date_of_birth = request.form.get("dateOfBirth", "")
        address = request.form.get("address", "").strip()

        success, message = update_patient_profile(
            user_id,
            full_name,
            phone_number,
            date_of_birth,
            address
        )

        flash(
            message,
            "success" if success else "error"
        )

        if success:
            session["user_name"] = full_name

    profile_data = get_patient_profile(user_id)

    if profile_data is None:

        flash("Patient profile not found.", "error")

        return redirect(url_for("home"))

    return render_template(
        "profile.html",
        profile=profile_data
    )