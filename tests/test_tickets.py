
from fastapi.testclient import TestClient


TICKET_DATA = {
    "title": "Unable to access account",
    "description": "I cannot log in to my account.",
    "category": "Technical",
    "priority": "High"
}


def test_create_ticket_success(client, logged_in_user):
    response = client.post("/tickets", json=TICKET_DATA)

    assert response.status_code == 201
    assert response.json()["title"] == TICKET_DATA["title"]
    assert response.json()["status"] == "Open"
    assert response.json()["user_id"] == logged_in_user["id"]


def test_get_my_tickets(client, logged_in_user):
    client.post("/tickets", json=TICKET_DATA)

    response = client.get("/tickets")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["user_id"] == logged_in_user["id"]


def test_get_ticket_by_id(client, logged_in_user):
    create_response = client.post("/tickets", json=TICKET_DATA)
    ticket_id = create_response.json()["id"]

    response = client.get(f"/tickets/{ticket_id}")

    assert response.status_code == 200
    assert response.json()["id"] == ticket_id


def test_update_ticket_put(client, logged_in_user):
    create_response = client.post("/tickets", json=TICKET_DATA)
    ticket_id = create_response.json()["id"]

    updated_data = {
        "title": "Updated account issue",
        "description": "The login issue is still occurring.",
        "category": "Technical",
        "priority": "Medium"
    }

    response = client.put(
        f"/tickets/{ticket_id}",
        json=updated_data
    )

    assert response.status_code == 200
    assert response.json()["title"] == "Updated account issue"
    assert response.json()["priority"] == "Medium"


def test_update_ticket_patch(client, logged_in_user):
    create_response = client.post("/tickets", json=TICKET_DATA)
    ticket_id = create_response.json()["id"]

    response = client.patch(
        f"/tickets/{ticket_id}",
        json={"priority": "Low"}
    )

    assert response.status_code == 200
    assert response.json()["priority"] == "Low"
    assert response.json()["title"] == TICKET_DATA["title"]


def test_delete_ticket(client, logged_in_user):
    create_response = client.post("/tickets", json=TICKET_DATA)
    ticket_id = create_response.json()["id"]

    delete_response = client.delete(f"/tickets/{ticket_id}")

    assert delete_response.status_code == 200

    get_response = client.get(f"/tickets/{ticket_id}")

    assert get_response.status_code == 404


def test_ticket_not_found(client, logged_in_user):
    response = client.get("/tickets/99999")

    assert response.status_code == 404


def test_ticket_creation_without_login(client):
    response = client.post("/tickets", json=TICKET_DATA)

    assert response.status_code == 401


def test_invalid_ticket_category(client, logged_in_user):
    invalid_data = TICKET_DATA.copy()
    invalid_data["category"] = "Hardware"

    response = client.post("/tickets", json=invalid_data)

    assert response.status_code == 422


def test_empty_ticket_title(client, logged_in_user):
    invalid_data = TICKET_DATA.copy()
    invalid_data["title"] = ""

    response = client.post("/tickets", json=invalid_data)

    assert response.status_code == 422


def test_empty_patch_body(client, logged_in_user):
    create_response = client.post("/tickets", json=TICKET_DATA)
    ticket_id = create_response.json()["id"]

    response = client.patch(
        f"/tickets/{ticket_id}",
        json={}
    )

    assert response.status_code == 422


def test_cross_user_ticket_access(client, logged_in_user):
    # User 1 creates a ticket.
    create_response = client.post("/tickets", json=TICKET_DATA)
    ticket_id = create_response.json()["id"]

    # A separate client logs in as User 2.
    second_client = TestClient(client.app)

    second_client.post(
        "/register",
        json={
            "name": "Second User",
            "email": "second@example.com",
            "password": "Password123"
        }
    )

    second_client.post(
        "/login",
        json={
            "email": "second@example.com",
            "password": "Password123"
        }
    )

    response = second_client.get(f"/tickets/{ticket_id}")

    assert response.status_code == 403
