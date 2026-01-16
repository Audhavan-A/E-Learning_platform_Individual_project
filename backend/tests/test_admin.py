def test_admin_delete_course(client):
    from app.database import get_db
    from app.models import User
    from app.auth import get_password_hash

    db = next(get_db())

    # ✅ Ensure admin exists (idempotent)
    admin = db.query(User).filter(User.email == "admin@learninghub.com").first()
    if not admin:
        admin = User(
            email="admin@learninghub.com",
            hashed_password=get_password_hash("admin123"),
            role="admin"
        )
        db.add(admin)
        db.commit()
        db.refresh(admin)

    # ✅ Login admin
    login = client.post("/auth/admin/login", json={
        "email": "admin@learninghub.com",
        "password": "123456"
    })

    assert login.status_code == 200
    assert "access_token" in login.json()
