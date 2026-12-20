import sqlite3

from src.controllers import admin_controller
from src.repositories.admin_repository import AdminRepository


# ==========================================
# HELPERS
# ==========================================

def login_as_admin(client):
    with client.session_transaction() as session:
        session["user_id"] = 1
        session["user_role"] = "admin"


def create_repository(database_path):
    def connection_factory():
        db = sqlite3.connect(str(database_path))
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA foreign_keys = ON")
        return db

    return AdminRepository(connection_factory)


def create_test_users(database_path):
    db = sqlite3.connect(str(database_path))

    db.executemany(
        """
        INSERT INTO Users
        (fullName, email, passwordHash, phoneNumber, role, accountStatus)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        [
            ("Patient One", "patient1@test.com", "hash", "01011111111", "patient", "active"),
            ("Doctor One", "doctor1@test.com", "hash", "01022222222", "doctor", "active"),
            ("Patient Two", "patient2@test.com", "hash", "01033333333", "patient", "inactive"),
            ("Admin One", "admin@test.com", "hash", "01044444444", "admin", "active"),
        ]
    )

    db.commit()
    db.close()


# ==========================================
# ADMIN ACCESS CONTROL
# ==========================================

def test_admin_dashboard_requires_login(client):
    response = client.get("/admin/dashboard")

    assert response.status_code == 302
    assert "/login" in response.location


def test_admin_dashboard_denies_patient(client):
    with client.session_transaction() as session:
        session["user_id"] = 10
        session["user_role"] = "patient"

    response = client.get("/admin/dashboard")

    assert response.status_code == 302


def test_admin_dashboard_access(client, monkeypatch):
    login_as_admin(client)

    monkeypatch.setattr(
        admin_controller,
        "render_template",
        lambda *args, **kwargs: "Admin Dashboard"
    )

    response = client.get("/admin/dashboard")

    assert response.status_code == 200
    assert b"Admin Dashboard" in response.data


# ==========================================
# MANAGE USERS
# ==========================================

def test_manage_users_without_search(client, monkeypatch):
    login_as_admin(client)

    monkeypatch.setattr(
        admin_controller,
        "get_all_users",
        lambda: [{"userId": 1, "fullName": "Patient One"}]
    )

    monkeypatch.setattr(
        admin_controller,
        "render_template",
        lambda *args, **kwargs: "Manage Users"
    )

    response = client.get("/admin/users")

    assert response.status_code == 200


def test_manage_users_with_search(client, monkeypatch):
    login_as_admin(client)

    searched = []

    def fake_search(term):
        searched.append(term)
        return []

    monkeypatch.setattr(admin_controller, "search_users", fake_search)
    monkeypatch.setattr(
        admin_controller,
        "render_template",
        lambda *args, **kwargs: "Search Results"
    )

    response = client.get("/admin/users?search=doctor")

    assert response.status_code == 200
    assert searched == ["doctor"]


# ==========================================
# EDIT USER
# ==========================================

def test_edit_user_not_found(client, monkeypatch):
    login_as_admin(client)

    monkeypatch.setattr(admin_controller, "get_all_users", lambda: [])

    response = client.get("/admin/users/999/edit")

    assert response.status_code == 302


def test_edit_user_get(client, monkeypatch):
    login_as_admin(client)

    monkeypatch.setattr(
        admin_controller,
        "get_all_users",
        lambda: [{"userId": 5, "fullName": "Test User"}]
    )

    monkeypatch.setattr(
        admin_controller,
        "render_template",
        lambda *args, **kwargs: "Edit User"
    )

    response = client.get("/admin/users/5/edit")

    assert response.status_code == 200


def test_edit_user_success(client, monkeypatch):
    login_as_admin(client)

    monkeypatch.setattr(
        admin_controller,
        "get_all_users",
        lambda: [{"userId": 5, "fullName": "Test User"}]
    )

    monkeypatch.setattr(
        admin_controller,
        "update_user",
        lambda *args: (True, "User updated successfully.")
    )

    response = client.post(
        "/admin/users/5/edit",
        data={
            "fullName": "Updated User",
            "email": "updated@test.com",
            "phoneNumber": "01000000000"
        }
    )

    assert response.status_code == 302


def test_edit_user_update_failure(client, monkeypatch):
    login_as_admin(client)

    monkeypatch.setattr(
        admin_controller,
        "get_all_users",
        lambda: [{"userId": 5, "fullName": "Test User"}]
    )

    monkeypatch.setattr(
        admin_controller,
        "update_user",
        lambda *args: (False, "Update failed.")
    )

    monkeypatch.setattr(
        admin_controller,
        "render_template",
        lambda *args, **kwargs: "Edit User"
    )

    response = client.post(
        "/admin/users/5/edit",
        data={
            "fullName": "Updated User",
            "email": "updated@test.com",
            "phoneNumber": "01000000000"
        }
    )

    assert response.status_code == 200


# ==========================================
# ACCOUNT STATUS
# ==========================================

def test_change_user_status_success(client, monkeypatch):
    login_as_admin(client)

    monkeypatch.setattr(
        admin_controller,
        "update_account_status",
        lambda *args: (True, "Status updated.")
    )

    response = client.post(
        "/admin/users/5/status",
        data={"status": "inactive"}
    )

    assert response.status_code == 302


def test_change_user_status_failure(client, monkeypatch):
    login_as_admin(client)

    monkeypatch.setattr(
        admin_controller,
        "update_account_status",
        lambda *args: (False, "User not found.")
    )

    response = client.post(
        "/admin/users/999/status",
        data={"status": "inactive"}
    )

    assert response.status_code == 302


# ==========================================
# SYSTEM USERS
# ==========================================

def test_system_users(client, monkeypatch):
    login_as_admin(client)

    monkeypatch.setattr(
        admin_controller,
        "get_system_user_information",
        lambda: []
    )

    monkeypatch.setattr(
        admin_controller,
        "render_template",
        lambda *args, **kwargs: "System Users"
    )

    response = client.get("/admin/system-users")

    assert response.status_code == 200


# ==========================================
# ADMIN REPOSITORY
# ==========================================

def test_repository_get_all_users(isolated_database):
    create_test_users(isolated_database)
    repo = create_repository(isolated_database)

    users = repo.get_all_users()

    assert len(users) == 3


def test_repository_search_users(isolated_database):
    create_test_users(isolated_database)
    repo = create_repository(isolated_database)

    users = repo.search_users("Patient")

    assert len(users) == 2


def test_repository_update_user_success(isolated_database):
    create_test_users(isolated_database)
    repo = create_repository(isolated_database)

    success, message = repo.update_user(
        1,
        "Updated Patient",
        "newpatient@test.com",
        "01099999999"
    )

    assert success is True
    assert message == "User updated successfully."


def test_repository_update_user_not_found(isolated_database):
    repo = create_repository(isolated_database)

    success, message = repo.update_user(
        999,
        "Unknown",
        "unknown@test.com",
        "01000000000"
    )

    assert success is False
    assert message == "User not found."


def test_repository_update_user_duplicate_email(isolated_database):
    create_test_users(isolated_database)
    repo = create_repository(isolated_database)

    success, message = repo.update_user(
        1,
        "Patient One",
        "doctor1@test.com",
        "01011111111"
    )

    assert success is False
    assert message == "This email is already registered."


def test_repository_update_account_status(isolated_database):
    create_test_users(isolated_database)
    repo = create_repository(isolated_database)

    success, message = repo.update_account_status(1, "inactive")

    assert success is True
    assert message == "Account status updated successfully."


def test_repository_update_status_not_found(isolated_database):
    repo = create_repository(isolated_database)

    success, message = repo.update_account_status(999, "inactive")

    assert success is False
    assert message == "User not found."


def test_repository_get_system_user_information(isolated_database):
    create_test_users(isolated_database)
    repo = create_repository(isolated_database)

    users = repo.get_system_user_information()

    assert len(users) == 4