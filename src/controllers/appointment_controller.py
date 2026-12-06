
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, session
)

from src.models.appointment_model import (
    book_appointment,
    get_patient_appointments,
    cancel_appointment,
    reschedule_appointment,
    get_doctor_appointments,
    update_appointment_status
)

from src.models.doctor_model import (
    get_doctor_by_id,
    get_doctor_available_slots
)

appointment = Blueprint("appointment", __name__)


def login_required(role=None):
    if "user_id" not in session:
        flash("Please login first.", "error")
        return False

    if role and session.get("user_role") != role:
        flash("Access denied.", "error")
        return False

    return True


# FR-09: Book Appointment
@appointment.route(
    "/doctors/<int:doctor_id>/book",
    methods=["GET", "POST"]
)
def book_doctor_appointment(doctor_id):

    if not login_required("patient"):
        return redirect(url_for("auth.login"))

    selected_doctor = get_doctor_by_id(doctor_id)

    if selected_doctor is None:
        return "Doctor not found", 404

    if request.method == "POST":
        slot_id = request.form.get("slotId", type=int)

        if slot_id is None:
            flash("Please select an appointment slot.", "error")
        else:
            success, message = book_appointment(
                session["user_id"], doctor_id, slot_id
            )

            flash(message, "success" if success else "error")

            if success:
                return redirect(
                    url_for("appointment.patient_appointments")
                )

    slots = get_doctor_available_slots(doctor_id)

    return render_template(
        "book_appointment.html",
        doctor=selected_doctor,
        slots=slots
    )


# FR-10: View Patient Appointments
@appointment.route("/patient/appointments")
def patient_appointments():

    if not login_required("patient"):
        return redirect(url_for("auth.login"))

    appointments = get_patient_appointments(session["user_id"])

    return render_template(
        "patient_appointments.html",
        appointments=appointments
    )


# FR-11: Cancel Appointment
@appointment.route(
    "/patient/appointments/<int:appointment_id>/cancel",
    methods=["POST"]
)
def cancel_patient_appointment(appointment_id):

    if not login_required("patient"):
        return redirect(url_for("auth.login"))

    success, message = cancel_appointment(
        appointment_id,
        session["user_id"]
    )

    flash(message, "success" if success else "error")

    return redirect(url_for("appointment.patient_appointments"))


# FR-12: Reschedule Appointment
@appointment.route(
    "/patient/appointments/<int:appointment_id>/reschedule",
    methods=["GET", "POST"]
)
def reschedule_patient_appointment(appointment_id):

    if not login_required("patient"):
        return redirect(url_for("auth.login"))

    if request.method == "POST":
        new_slot_id = request.form.get("slotId", type=int)

        if new_slot_id is None:
            flash("Please select a new appointment slot.", "error")
        else:
            success, message = reschedule_appointment(
                appointment_id,
                session["user_id"],
                new_slot_id
            )

            flash(message, "success" if success else "error")

            if success:
                return redirect(
                    url_for("appointment.patient_appointments")
                )

    appointments = get_patient_appointments(session["user_id"])

    selected_appointment = next(
        (
            item for item in appointments
            if item["appointmentId"] == appointment_id
        ),
        None
    )

    if selected_appointment is None:
        return "Appointment not found", 404

    slots = get_doctor_available_slots(
        selected_appointment["doctorId"]
    )

    return render_template(
        "reschedule_appointment.html",
        appointment=selected_appointment,
        slots=slots
    )


# FR-14: View Doctor Appointments
@appointment.route("/doctor/appointments")
def doctor_appointments():

    if not login_required("doctor"):
        return redirect(url_for("auth.login"))

    appointments = get_doctor_appointments(session["user_id"])

    return render_template(
        "doctor_appointments.html",
        appointments=appointments
    )


# FR-15: Update Appointment Status
@appointment.route(
    "/doctor/appointments/<int:appointment_id>/status",
    methods=["POST"]
)
def update_status(appointment_id):

    if not login_required("doctor"):
        return redirect(url_for("auth.login"))

    new_status = request.form.get("status", "").strip()

    success, message = update_appointment_status(
        appointment_id,
        session["user_id"],
        new_status
    )

    flash(message, "success" if success else "error")

    return redirect(url_for("appointment.doctor_appointments"))
