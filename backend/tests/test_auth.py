from app.models.user import User
from app.models.business_member import BusinessMember


def test_register_argon2id_and_business_member(client, app):
    res = client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Alice Founder",
            "email": "alice@example.com",
            "password": "SecretPassword123!",
            "business_name": "Alice Labs",
        },
    )
    assert res.status_code == 201
    body = res.get_json()
    assert "access_token" in body
    assert "refresh_token" in body

    with app.app_context():
        user = User.query.filter_by(email="alice@example.com").first()
        assert user is not None
        assert user.password_hash != "SecretPassword123!"
        assert user.password_hash.startswith("$argon2")
        member = BusinessMember.query.filter_by(user_id=user.id).first()
        assert member is not None and member.role == "owner"


def test_register_validation_and_duplicate_email(client):
    assert client.post("/api/v1/auth/register", json={"email": "a@b.com"}).status_code == 400
    assert client.post(
        "/api/v1/auth/register",
        json={"full_name": "A", "email": "not-an-email", "password": "Password123!"},
    ).status_code == 400
    assert client.post(
        "/api/v1/auth/register",
        json={"full_name": "A", "email": "a@b.com", "password": "123"},
    ).status_code == 400

    assert client.post(
        "/api/v1/auth/register",
        json={"full_name": "A", "email": "dup@b.com", "password": "Password123!"},
    ).status_code == 201
    assert client.post(
        "/api/v1/auth/register",
        json={"full_name": "B", "email": "dup@b.com", "password": "Password123!"},
    ).status_code == 409


def test_login_refresh_logout_and_password_reset(client):
    client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Bob Builder",
            "email": "bob@example.com",
            "password": "InitialPass123!",
            "business_name": "Bob Co",
        },
    )
    assert client.post(
        "/api/v1/auth/login",
        json={"email": "bob@example.com", "password": "WrongPassword"},
    ).status_code == 401
    assert client.post(
        "/api/v1/auth/login",
        json={"email": "nobody@example.com", "password": "InitialPass123!"},
    ).status_code == 401

    login = client.post(
        "/api/v1/auth/login",
        json={"email": "bob@example.com", "password": "InitialPass123!"},
    )
    assert login.status_code == 200
    tokens = login.get_json()

    # Refresh token
    ref = client.post(
        "/api/v1/auth/refresh",
        headers={"Authorization": f"Bearer {tokens['refresh_token']}"},
    )
    assert ref.status_code == 200
    assert "access_token" in ref.get_json()

    # Forgot & Reset password
    forgot = client.post("/api/v1/auth/forgot-password", json={"email": "bob@example.com"})
    assert forgot.status_code == 200
    reset_token = forgot.get_json()["reset_token"]
    assert client.post(
        "/api/v1/auth/reset-password",
        json={"token": reset_token, "new_password": "NewStrongPassword999!"},
    ).status_code == 200
    assert client.post(
        "/api/v1/auth/login",
        json={"email": "bob@example.com", "password": "NewStrongPassword999!"},
    ).status_code == 200

    # Logout revokes access token
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}
    assert client.post("/api/v1/auth/logout", headers=headers).status_code == 200
    assert client.get("/api/v1/auth/me", headers=headers).status_code == 401


def test_missing_and_invalid_tokens(client):
    assert client.get("/api/v1/auth/me").status_code == 401
    assert client.get(
        "/api/v1/auth/me", headers={"Authorization": "Bearer invalid.jwt.token"}
    ).status_code == 422
