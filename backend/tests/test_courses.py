def test_instructor_create_course(client):
    client.post("/auth/instructor/signup", json={
        "email": "inst1@test.com",
        "password": "password123",
        "name": "Instructor One"
    })

    login = client.post("/auth/instructor/login", json={
        "email": "inst1@test.com",
        "password": "password123"
    })

    token = login.json()["access_token"]

    res = client.post(
        "/courses/",
        json={"title": "Test Course"},
        headers={"Authorization": f"Bearer {token}"}
    )

    assert res.status_code == 200
    assert res.json()["title"] == "Test Course"
