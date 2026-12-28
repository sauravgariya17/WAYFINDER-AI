from datetime import datetime, timedelta, timezone

import jwt

from app.core.config import settings


def test_register_user(client):
    response = client.post(
        "/auth/register",
        json={
            "name": "Test User",
            "email": "Test@Example.com",
            "password": "TestPassword123",
        },
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Test User"
    assert data["email"] == "test@example.com"  # normalized
    assert data["role"] == "user"
    assert "hashed_password" not in data
    assert "password" not in data


def test_weak_password_rejected(client):
    response = client.post(
        "/auth/register",
        json={
            "name": "Weak Pass",
            "email": "weak@example.com",
            "password": "passwordonly",
        },
    )
    assert response.status_code == 422


def test_duplicate_registration(client):
    user_data = {
        "name": "Test User",
        "email": "duplicate@example.com",
        "password": "TestPassword123",
    }
    assert client.post("/auth/register", json=user_data).status_code == 201
    assert client.post("/auth/register", json=user_data).status_code == 409


def test_login_and_profile(client):
    client.post(
        "/auth/register",
        json={
            "name": "Login User",
            "email": "login@example.com",
            "password": "TestPassword123",
        },
    )
    login_res = client.post(
        "/auth/login",
        json={"email": "login@example.com", "password": "TestPassword123"},
    )
    assert login_res.status_code == 200
    tokens = login_res.json()
    assert "access_token" in tokens
    assert "refresh_token" in tokens
    assert tokens["token_type"] == "bearer"

    me_res = client.get(
        "/auth/me",
        headers={"Authorization": f"Bearer {tokens['access_token']}"},
    )
    assert me_res.status_code == 200
    assert me_res.json()["email"] == "login@example.com"


def test_login_wrong_password(client):
    client.post(
        "/auth/register",
        json={
            "name": "Test User",
            "email": "wrong@example.com",
            "password": "TestPassword123",
        },
    )
    response = client.post(
        "/auth/login",
        json={"email": "wrong@example.com", "password": "IncorrectPassword1"},
    )
    assert response.status_code == 401


def test_profile_without_or_invalid_token(client):
    assert client.get("/auth/me").status_code == 401
    assert (
        client.get("/auth/me", headers={"Authorization": "Bearer not.a.jwt"}).status_code
        == 401
    )


def test_expired_token_rejected(client):
    expired = jwt.encode(
        {
            "sub": "1",
            "type": "access",
            "exp": datetime.now(timezone.utc) - timedelta(minutes=5),
        },
        settings.jwt_secret_key,
        algorithm=settings.jwt_algorithm,
    )
    assert (
        client.get("/auth/me", headers={"Authorization": f"Bearer {expired}"}).status_code
        == 401
    )


def test_refresh_rotation_and_reuse_detection(client):
    client.post(
        "/auth/register",
        json={
            "name": "Rotate User",
            "email": "rotate@example.com",
            "password": "TestPassword123",
        },
    )
    login = client.post(
        "/auth/login",
        json={"email": "rotate@example.com", "password": "TestPassword123"},
    ).json()
    old_refresh = login["refresh_token"]

    # Using refresh token as access token must fail
    assert (
        client.get("/auth/me", headers={"Authorization": f"Bearer {old_refresh}"}).status_code
        == 401
    )

    refreshed = client.post("/auth/refresh", json={"refresh_token": old_refresh})
    assert refreshed.status_code == 200
    new_refresh = refreshed.json()["refresh_token"]
    assert new_refresh != old_refresh

    # Reusing revoked token must fail and revoke active sessions
    reuse = client.post("/auth/refresh", json={"refresh_token": old_refresh})
    assert reuse.status_code == 401

    after_reuse = client.post("/auth/refresh", json={"refresh_token": new_refresh})
    assert after_reuse.status_code == 401


def test_logout_profile_update_preferences_and_password_change(client):
    client.post(
        "/auth/register",
        json={
            "name": "Pref User",
            "email": "pref@example.com",
            "password": "OldPassword123",
        },
    )
    tokens = client.post(
        "/auth/login",
        json={"email": "pref@example.com", "password": "OldPassword123"},
    ).json()
    headers = {"Authorization": f"Bearer {tokens['access_token']}"}

    # Update profile
    upd = client.put(
        "/auth/me",
        json={"name": "Updated Name", "bio": "Mountain lover"},
        headers=headers,
    )
    assert upd.status_code == 200
    assert upd.json()["name"] == "Updated Name"

    # Update preferences
    pref = client.put(
        "/auth/preferences",
        json={"preferred_currency": "usd", "travel_style": "adventure"},
        headers=headers,
    )
    assert pref.status_code == 200
    assert pref.json()["preferred_currency"] == "USD"

    # Change password revokes old refresh token
    chg = client.post(
        "/auth/change-password",
        json={"current_password": "OldPassword123", "new_password": "NewPassword456"},
        headers=headers,
    )
    assert chg.status_code == 200
    assert (
        client.post("/auth/refresh", json={"refresh_token": tokens["refresh_token"]}).status_code
        == 401
    )

    # Login with new password succeeds
    new_login = client.post(
        "/auth/login",
        json={"email": "pref@example.com", "password": "NewPassword456"},
    )
    assert new_login.status_code == 200

    # Logout revokes refresh token
    logout = client.post(
        "/auth/logout",
        json={"refresh_token": new_login.json()["refresh_token"]},
    )
    assert logout.status_code == 200
    assert (
        client.post(
            "/auth/refresh", json={"refresh_token": new_login.json()["refresh_token"]}
        ).status_code
        == 401
    )
