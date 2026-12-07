
from src.database.db import get_db_connection


def get_all_users():
    db = get_db_connection()

    try:
        users = db.execute("""
            SELECT userId, fullName, email, phoneNumber, role, accountStatus
            FROM Users
            WHERE role IN ('patient', 'doctor')
            ORDER BY fullName
        """).fetchall()

        return users

    finally:
        db.close()


def search_users(search_term):
    db = get_db_connection()

    try:
        users = db.execute("""
            SELECT userId, fullName, email, phoneNumber, role, accountStatus
            FROM Users
            WHERE role IN ('patient', 'doctor')
              AND (
                  fullName LIKE ?
                  OR email LIKE ?
              )
            ORDER BY fullName
        """, (
            f"%{search_term}%",
            f"%{search_term}%"
        )).fetchall()

        return users

    finally:
        db.close()


def update_user(user_id, full_name, email, phone_number):
    if not full_name or not full_name.strip():
        return False, "Full name is required."

    if not email or not email.strip():
        return False, "Email is required."

    db = get_db_connection()

    try:
        cursor = db.execute("""
            UPDATE Users
            SET fullName = ?, email = ?, phoneNumber = ?
            WHERE userId = ?
              AND role IN ('patient', 'doctor')
        """, (
            full_name.strip(),
            email.strip().lower(),
            phone_number.strip(),
            user_id
        ))

        if cursor.rowcount == 0:
            db.rollback()
            return False, "User not found."

        db.commit()
        return True, "User updated successfully."

    except Exception as error:
        db.rollback()

        if "UNIQUE constraint failed" in str(error):
            return False, "This email is already registered."

        raise

    finally:
        db.close()


def update_account_status(user_id, status):
    if status not in ("active", "inactive"):
        return False, "Invalid account status."

    db = get_db_connection()

    try:
        cursor = db.execute("""
            UPDATE Users
            SET accountStatus = ?
            WHERE userId = ?
              AND role IN ('patient', 'doctor')
        """, (status, user_id))

        if cursor.rowcount == 0:
            db.rollback()
            return False, "User not found."

        db.commit()
        return True, "Account status updated successfully."

    finally:
        db.close()
def get_system_user_information():
    db = get_db_connection()
    try:
        users = db.execute("""
            SELECT userId, fullName, email, role, accountStatus
            FROM Users
            ORDER BY role, fullName
        """).fetchall()
        return users
    finally:
        db.close()