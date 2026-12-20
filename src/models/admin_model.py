from src.database.db import get_db_connection
from src.repositories.admin_repository import AdminRepository


def get_admin_repository():
    return AdminRepository(get_db_connection)


def get_all_users():
    return get_admin_repository().get_all_users()


def search_users(search_term):
    return get_admin_repository().search_users(search_term)


def update_user(user_id, full_name, email, phone_number):

    if not full_name or not full_name.strip():
        return False, "Full name is required."

    if not email or not email.strip():
        return False, "Email is required."

    return get_admin_repository().update_user(
        user_id,
        full_name.strip(),
        email.strip().lower(),
        phone_number.strip()
    )


def update_account_status(user_id, status):

    if status not in ("active", "inactive"):
        return False, "Invalid account status."

    return get_admin_repository().update_account_status(
        user_id,
        status
    )


def get_system_user_information():
    return get_admin_repository().get_system_user_information()