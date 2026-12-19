from src.models.user_model import create_user


def test_logout_clears_user_session(client, isolated_database):

    # Create a patient.
    success, _ = create_user(
        "Logout Patient",
        "logout@test.com",
        "StrongPass123",
        "01000000000"
    )

    assert success is True

    # Login first.
    login_response = client.post(
        "/login",
        data={
            "email": "logout@test.com",
            "password": "StrongPass123"
        }
    )

    assert login_response.status_code == 302

    with client.session_transaction() as session:
        assert "user_id" in session

    # Logout using POST.
    logout_response = client.post(
        "/logout",
        follow_redirects=True
    )

    assert logout_response.status_code == 200

    with client.session_transaction() as session:
        assert "user_id" not in session
        assert "user_role" not in session
        assert "user_name" not in session