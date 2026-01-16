from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_student_signup_and_login():
    # ---------- SIGNUP ----------
    signup_data = {
        "email": "student_test@example.com",
        "password": "password123",
        "name": "Test Student"
    }

    signup_response = client.post(
        "/auth/student/signup",
        json=signup_data
    )

    # signup may return 200 or 400 if user already exists
    assert signup_response.status_code in (200, 400)

    # ---------- LOGIN ----------
    login_response = client.post(
        "/auth/student/login",
        json={
            "email": "student_test@example.com",
            "password": "password123"
        }
    )

    assert login_response.status_code == 200

    data = login_response.json()

    assert "access_token" in data
    assert data["token_type"] == "bearer"
