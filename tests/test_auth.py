
def test_register_user_success(client):
    response = client.post(
        "/register",
        json={
            "name": "Charu Test",
            "email": "charu@example.com",
            "password": "Password123"
        }
    )

    assert response.status_code == 201
    assert response.json()["name"] == "Charu Test"
    assert response.json()["role"] == "user"
    assert "password" not in response.json()


def test_register_duplicate_email(client):
    user_data = {
        "name": "Test User",
        "email": "duplicate@example.com",
        "password": "Password123"
    }

    first_response = client.post("/register", json=user_data)
    second_response = client.post("/register", json=user_data)

    assert first_response.status_code == 201
    assert second_response.status_code == 409


def test_login_success(client):
    client.post(
        "/register",
        json={
            "name": "Login User",
            "email": "login@example.com",
            "password": "Password123"
        }
    )

    response = client.post(
        "/login",
        json={
            "email": "login@example.com",
            "password": "Password123"
        }
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Login successful."


def test_login_invalid_password(client):
    client.post(
        "/register",
        json={
            "name": "Login User",
            "email": "login@example.com",
            "password": "Password123"
        }
    )

    response = client.post(
        "/login",
        json={
            "email": "login@example.com",
            "password": "WrongPassword123"
        }
    )

    assert response.status_code == 401


def test_login_nonexistent_user(client):
    response = client.post(
        "/login",
        json={
            "email": "missing@example.com",
            "password": "Password123"
        }
    )

    assert response.status_code == 401


def test_logout_success(client, logged_in_user):
    response = client.post("/logout")

    assert response.status_code == 200

    protected_response = client.get("/tickets")

    assert protected_response.status_code == 401


def test_protected_endpoint_without_login(client):
    response = client.get("/tickets")

    assert response.status_code == 401
