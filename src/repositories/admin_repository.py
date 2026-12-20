class AdminRepository:
    """Handles database operations for admin user management."""

    def __init__(self, connection_factory):
        self.connection_factory = connection_factory

    def get_all_users(self):
        db = self.connection_factory()

        try:
            return db.execute("""
                SELECT userId, fullName, email, phoneNumber, role, accountStatus
                FROM Users
                WHERE role IN ('patient', 'doctor')
                ORDER BY fullName
            """).fetchall()

        finally:
            db.close()

    def search_users(self, search_term):
        db = self.connection_factory()

        try:
            return db.execute("""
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

        finally:
            db.close()

    def update_user(self, user_id, full_name, email, phone_number):
        db = self.connection_factory()

        try:
            cursor = db.execute("""
                UPDATE Users
                SET fullName = ?, email = ?, phoneNumber = ?
                WHERE userId = ?
                  AND role IN ('patient', 'doctor')
            """, (
                full_name,
                email,
                phone_number,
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

    def update_account_status(self, user_id, status):
        db = self.connection_factory()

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

    def get_system_user_information(self):
        db = self.connection_factory()

        try:
            return db.execute("""
                SELECT userId, fullName, email, role, accountStatus
                FROM Users
                ORDER BY role, fullName
            """).fetchall()

        finally:
            db.close()