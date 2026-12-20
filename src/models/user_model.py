from werkzeug.security import generate_password_hash, check_password_hash

from src.database.db import get_db_connection
from src.repositories.user_repository import UserRepository


# Create the repository using the current database connection function.
# This also allows our existing tests to replace the connection function.
def get_user_repository():
    return UserRepository(get_db_connection)


def create_user(full_name, email, password, phone_number,
                role="patient", specialization=None):

    # Only patients and doctors can register publicly
    if role not in ("patient", "doctor"):
        return False, "Invalid account type."

    if not full_name or not email or not password:
        return False, "Please complete all required fields."

    if len(password) < 8:
        return False, "Password must contain at least 8 characters."

    if role == "doctor" and not specialization:
        return False, "Please enter your specialization."

    password_hash = generate_password_hash(password)

    repository = get_user_repository()

    try:
        repository.create_user(
            full_name.strip(),
            email.strip().lower(),
            password_hash,
            phone_number.strip(),
            role,
            specialization.strip() if specialization else None
        )

        return True, "Registration successful!"

    except Exception as error:

        if "UNIQUE constraint failed" in str(error):
            return False, "This email is already registered."

        raise


def verify_password(stored_hash, password):
    return check_password_hash(stored_hash, password)


def authenticate_user(email, password):

    repository = get_user_repository()

    user = repository.get_user_by_email(
        email.strip().lower()
    )

    if user is None:
        return None, "Invalid email or password."

    if user["accountStatus"] != "active":
        return None, "Your account is inactive."

    if not verify_password(user["passwordHash"], password):
        return None, "Invalid email or password."

    return user, "Login successful!"


def get_patient_profile(user_id):

    repository = get_user_repository()

    return repository.get_patient_profile(user_id)


def update_patient_profile(
    user_id, full_name, phone_number,
    date_of_birth, address
):

    if not full_name or not full_name.strip():
        return False, "Full name is required."

    repository = get_user_repository()

    success = repository.update_patient_profile(
        user_id,
        full_name.strip(),
        phone_number.strip(),
        date_of_birth or None,
        address.strip()
    )

    if not success:
        return False, "Patient profile not found."

    return True, "Profile updated successfully!"