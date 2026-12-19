
import sqlite3

from src.models.user_model import create_user


def test_login_and_inactive_account_rejection(client, isolated_database):

    # Create an active patient.
    success, _ = create_user(
        "Active Patient",
        "active@test.com",
        "StrongPass123",
        "01000000000"
    )

    assert success is True

    # Correct login.
    response = client.post(
        "/login",
        data={
            "email": "active@test.com",
            "password": "StrongPass123"
        }
    )

    assert response.status_code == 302

    with client.session_transaction() as session:
        assert session["user_role"] == "patient"
        assert session["user_name"] == "Active Patient"

    # Log out before testing other login attempts.
    client.post("/logout")

    # Incorrect password.
    response = client.post(
        "/login",
        data={
            "email": "active@test.com",
            "password": "WrongPass123"
        }
    )

    assert b"Invalid email or password" in response.data

    # Make the account inactive.
    db = sqlite3.connect(str(isolated_database))

    db.execute(
        "UPDATE Users SET accountStatus = 'inactive' WHERE email = ?",
        ("active@test.com",)
    )

    db.commit()
    db.close()

    # Inactive account must be rejected.
    response = client.post(
        "/login",
        data={
            "email": "active@test.com",
            "password": "StrongPass123"
        }
    )

    assert b"inactive" in response.data.lower()

    with client.session_transaction() as session:
        assert "user_id" not in session
