
from flask import (
    Blueprint, render_template, request,
    redirect, url_for, flash, session
)

from src.models.admin_model import (
    get_all_users,
    search_users,
    update_user,
    update_account_status,
    get_system_user_information
)

admin = Blueprint("admin", __name__)


# =========================
# ADMIN ACCESS CONTROL
# =========================

def admin_required():

    if "user_id" not in session:
        flash("Please login first.", "error")
        return redirect(url_for("auth.login"))

    if session.get("user_role") != "admin":
        flash("Access denied. Administrators only.", "error")
        return redirect(url_for("home"))

    return None


# =========================
# ADMIN DASHBOARD
# =========================

@admin.route("/admin/dashboard")
def dashboard():

    access = admin_required()

    if access:
        return access

    return render_template("admin_dashboard.html")


# =========================
# MANAGE USERS
# =========================

@admin.route("/admin/users")
def manage_users():

    access = admin_required()

    if access:
        return access

    search_term = request.args.get("search", "").strip()

    if search_term:
        users = search_users(search_term)
    else:
        users = get_all_users()

    return render_template(
        "manage_users.html",
        users=users,
        search_term=search_term
    )


# =========================
# EDIT USER
# =========================

@admin.route(
    "/admin/users/<int:user_id>/edit",
    methods=["GET", "POST"]
)
def edit_user(user_id):

    access = admin_required()

    if access:
        return access

    users = get_all_users()

    selected_user = next(
        (
            user for user in users
            if user["userId"] == user_id
        ),
        None
    )

    if selected_user is None:
        flash("User not found.", "error")
        return redirect(url_for("admin.manage_users"))

    if request.method == "POST":

        success, message = update_user(
            user_id,
            request.form.get("fullName", "").strip(),
            request.form.get("email", "").strip(),
            request.form.get("phoneNumber", "").strip()
        )

        flash(
            message,
            "success" if success else "error"
        )

        if success:
            return redirect(url_for("admin.manage_users"))

    return render_template(
        "edit_user.html",
        user=selected_user
    )


# =========================
# CHANGE ACCOUNT STATUS
# =========================

@admin.route(
    "/admin/users/<int:user_id>/status",
    methods=["POST"]
)
def change_user_status(user_id):

    access = admin_required()

    if access:
        return access

    status = request.form.get("status", "")

    success, message = update_account_status(
        user_id,
        status
    )

    flash(
        message,
        "success" if success else "error"
    )

    return redirect(url_for("admin.manage_users"))


# =========================
# SYSTEM USERS
# =========================

@admin.route("/admin/system-users")
def system_users():

    access = admin_required()

    if access:
        return access

    users = get_system_user_information()

    return render_template(
        "system_users.html",
        users=users
    )
