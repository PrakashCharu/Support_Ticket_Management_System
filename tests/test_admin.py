
from fastapi.testclient import TestClient


TICKET_DATA = {
    "title": "Network connectivity issue",
    "description": "The office network is not working.",
    "category": "Technical",
    "priority": "Medium"
}


def test_admin_dashboard_access(admin_client):
    response = admin_client.get("/admin/dashboard")

    assert response.status_code == 200
    assert "total_users" in response.json()
    assert "total_tickets" in response.json()


def test_admin_users_access(admin_client):
    response = admin_client.get("/admin/users")

    assert response.status_code == 200

    for user in response.json():
        assert "password" not in user


def test_admin_cannot_be_created_through_public_registration(client):
    response = client.post(
        "/register",
        json={
            "name": "Unauthorized Admin",
            "email": "fakeadmin@example.com",
            "password": "Password123",
            "role": "admin"
        }
    )

    # Extra fields are ignored by the current Pydantic schema.
    # Public registration must still create a normal user.
    assert response.status_code == 201
    assert response.json()["role"] == "user"


def test_normal_user_cannot_access_admin_dashboard(
    client,
    logged_in_user
):
    response = client.get("/admin/dashboard")

    assert response.status_code == 403


def test_normal_user_cannot_view_all_users(
    client,
    logged_in_user
):
    response = client.get("/admin/users")

    assert response.status_code == 403


def test_normal_user_cannot_view_all_tickets(
    client,
    logged_in_user
):
    response = client.get("/admin/tickets")

    assert response.status_code == 403


def test_admin_can_view_all_tickets(admin_client, create_user):
    # Create a normal user in the test database.
    normal_user = create_user(
        name="Ticket Owner",
        email="owner@example.com",
        password="Password123"
    )

    # Use a separate client to create a ticket as that user.
    owner_client = TestClient(admin_client.app)

    owner_client.post(
        "/login",
        json={
            "email": "owner@example.com",
            "password": "Password123"
        }
    )

    owner_client.post("/tickets", json=TICKET_DATA)

    response = admin_client.get("/admin/tickets")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["owner"]["id"] == normal_user.id


def test_admin_can_update_ticket_status(admin_client, create_user):
    create_user(
        name="Ticket Owner",
        email="owner@example.com",
        password="Password123"
    )

    owner_client = TestClient(admin_client.app)

    owner_client.post(
        "/login",
        json={
            "email": "owner@example.com",
            "password": "Password123"
        }
    )

    create_response = owner_client.post("/tickets", json=TICKET_DATA)
    ticket_id = create_response.json()["id"]

    response = admin_client.patch(
        f"/admin/tickets/{ticket_id}",
        json={"status": "In Progress"}
    )

    assert response.status_code == 200
    assert response.json()["status"] == "In Progress"


def test_admin_ticket_not_found(admin_client):
    response = admin_client.patch(
        "/admin/tickets/99999",
        json={"status": "Resolved"}
    )

    assert response.status_code == 404
