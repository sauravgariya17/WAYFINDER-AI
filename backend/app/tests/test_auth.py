
def test_register_user(client):
    response = client.post(
        "/auth/register",
        json={
            "name": "Test User",
            "email": "test@example.com",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 201
    data = response.json()

    assert data["name"] == "Test User"
    assert data["email"] == "test@example.com"
    assert "hashed_password" not in data
    assert "password" not in data


def test_duplicate_registration(client):
    user_data = {
        "name": "Test User",
        "email": "duplicate@example.com",
        "password": "TestPassword123"
    }

    client.post("/auth/register", json=user_data)
    response = client.post("/auth/register", json=user_data)

    assert response.status_code == 409


def test_login_user(client):
    client.post(
        "/auth/register",
        json={
            "name": "Test User",
            "email": "login@example.com",
            "password": "TestPassword123"
        }
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "login@example.com",
            "password": "TestPassword123"
        }
    )

    assert response.status_code == 200
    assert "access_token" in response.json()
    assert response.json()["token_type"] == "bearer"


def test_login_wrong_password(client):
    client.post(
        "/auth/register",
        json={
            "name": "Test User",
            "email": "wrong@example.com",
            "password": "TestPassword123"
        }
    )

    response = client.post(
        "/auth/login",
        json={
            "email": "wrong@example.com",
            "password": "IncorrectPassword"
        }
    )

    assert response.status_code == 401


def test_profile_without_token(client):
    response = client.get("/auth/me")

    assert response.status_code == 401
