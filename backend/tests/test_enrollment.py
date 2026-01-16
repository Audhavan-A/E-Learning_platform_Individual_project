def test_student_enroll_course(client):
    # student
    client.post("/auth/student/signup", json={
        "email": "student2@test.com",
        "password": "password123",
        "name": "Student Two"
    })
    s_login = client.post("/auth/student/login", json={
        "email": "student2@test.com",
        "password": "password123"
    })
    student_token = s_login.json()["access_token"]

    # instructor
    client.post("/auth/instructor/signup", json={
        "email": "inst2@test.com",
        "password": "password123",
        "name": "Instructor Two"
    })
    i_login = client.post("/auth/instructor/login", json={
        "email": "inst2@test.com",
        "password": "password123"
    })
    inst_token = i_login.json()["access_token"]

    # course
    course = client.post(
        "/courses/",
        json={"title": "Enroll Course"},
        headers={"Authorization": f"Bearer {inst_token}"}
    ).json()

    res = client.post(
        "/enrollments/",
        json={"course_id": course["id"]},
        headers={"Authorization": f"Bearer {student_token}"}
    )

    assert res.status_code == 200
