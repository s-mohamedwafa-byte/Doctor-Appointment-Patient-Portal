from datetime import date, datetime

from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    session
)

from src.models.doctor_model import (
    get_all_doctors,
    search_doctors,
    get_doctor_by_id,
    get_doctor_available_slots,
    add_availability_slot,
    get_doctor_all_slots,
    update_slot_availability
)

doctor = Blueprint("doctor", __name__)


# =========================
# Helper: Check Doctor Access
# =========================

def doctor_owns_profile(doctor_id):

    if "user_id" not in session:
        flash("Please login first.", "error")
        return False

    if session.get("user_role") != "doctor":
        flash("Access denied. Doctors only.", "error")
        return False

    try:
        if int(session["user_id"]) != doctor_id:
            flash(
                "You can only manage your own availability.",
                "error"
            )
            return False

    except (ValueError, TypeError):
        return False

    return True


# =========================
# FR-05 and FR-06:
# Browse and Search Doctors
# =========================

@doctor.route("/doctors")
def browse_doctors():

    search_term = request.args.get("search", "").strip()

    if search_term:
        doctors = search_doctors(search_term)
    else:
        doctors = get_all_doctors()

    return render_template(
        "doctors.html",
        doctors=doctors,
        search_term=search_term
    )


# =========================
# FR-07: View Doctor Details
# =========================

@doctor.route("/doctors/<int:doctor_id>")
def doctor_details(doctor_id):

    selected_doctor = get_doctor_by_id(doctor_id)

    if selected_doctor is None:
        return "Doctor not found", 404

    return render_template(
        "doctor_details.html",
        doctor=selected_doctor
    )


# =========================
# FR-08: View Available Slots
# =========================

@doctor.route("/doctors/<int:doctor_id>/availability")
def doctor_availability(doctor_id):

    selected_doctor = get_doctor_by_id(doctor_id)

    if selected_doctor is None:
        return "Doctor not found", 404

    slots = get_doctor_available_slots(doctor_id)

    return render_template(
        "doctor_availability.html",
        doctor=selected_doctor,
        slots=slots
    )


# =========================
# FR-13: Manage Doctor Availability
# =========================

@doctor.route(
    "/doctors/<int:doctor_id>/manage-availability",
    methods=["GET", "POST"]
)
def manage_availability(doctor_id):

    if not doctor_owns_profile(doctor_id):

        if "user_id" not in session:
            return redirect(url_for("auth.login"))

        return redirect(url_for("home"))

    selected_doctor = get_doctor_by_id(doctor_id)

    if selected_doctor is None:
        return "Doctor not found", 404

    message = None
    message_type = None

    if request.method == "POST":

        slot_date = request.form.get("date", "").strip()
        start_time = request.form.get("startTime", "").strip()
        end_time = request.form.get("endTime", "").strip()

        try:

            parsed_date = datetime.strptime(
                slot_date, "%Y-%m-%d"
            ).date()

            datetime.strptime(start_time, "%H:%M")
            datetime.strptime(end_time, "%H:%M")

            if parsed_date < date.today():
                raise ValueError(
                    "Date cannot be in the past."
                )

            if parsed_date == date.today():

                current_time = datetime.now().strftime("%H:%M")

                if start_time <= current_time:
                    raise ValueError(
                        "Start time must be in the future."
                    )

            if start_time >= end_time:
                raise ValueError(
                    "End time must be after start time."
                )

            success, message = add_availability_slot(
                doctor_id,
                slot_date,
                start_time,
                end_time
            )

            message_type = (
                "success" if success else "error"
            )

        except ValueError as error:

            message = str(error)
            message_type = "error"

    slots = get_doctor_all_slots(doctor_id)

    return render_template(
        "manage_availability.html",
        doctor=selected_doctor,
        slots=slots,
        message=message,
        message_type=message_type,
        today=date.today().isoformat()
    )


# =========================
# FR-13: Toggle Slot Availability
# =========================

@doctor.route(
    "/doctors/<int:doctor_id>/slots/<int:slot_id>/availability",
    methods=["POST"]
)
def toggle_slot_availability(doctor_id, slot_id):

    if not doctor_owns_profile(doctor_id):

        if "user_id" not in session:
            return redirect(url_for("auth.login"))

        return redirect(url_for("home"))

    selected_doctor = get_doctor_by_id(doctor_id)

    if selected_doctor is None:
        return "Doctor not found", 404

    is_available = request.form.get("isAvailable")

    if is_available not in ("0", "1"):
        return "Invalid availability value", 400

    updated = update_slot_availability(
        slot_id,
        doctor_id,
        int(is_available)
    )

    if not updated:
        return "Slot not found or cannot be updated", 404

    flash(
        "Availability updated successfully.",
        "success"
    )

    return redirect(
        url_for(
            "doctor.manage_availability",
            doctor_id=doctor_id
        )
    )
