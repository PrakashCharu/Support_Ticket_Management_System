
from datetime import datetime, timezone
from types import SimpleNamespace
from unittest.mock import MagicMock

from fastapi.testclient import TestClient

import main
from crud import create_ticket, get_ticket_by_id, get_user_tickets
from schemas import TicketCreate
from database import get_db


def make_fake_ticket():
    now = datetime.now(timezone.utc)

    return SimpleNamespace(
        id=1,
        title="Mocked support ticket",
        description="This ticket is used for testing.",
        category="Technical",
        priority="High",
        status="Open",
        user_id=1,
        created_at=now,
        updated_at=now
    )


def test_mocked_get_tickets_success(
    client,
    logged_in_user,
    monkeypatch
):
    fake_ticket = make_fake_ticket()

    mocked_get = MagicMock(return_value=[fake_ticket])

    monkeypatch.setattr(main, "get_user_tickets", mocked_get)

    response = client.get("/tickets")

    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["title"] == "Mocked support ticket"

    mocked_get.assert_called_once()


def test_mocked_get_ticket_not_found(
    client,
    logged_in_user,
    monkeypatch
):
    mocked_get = MagicMock(return_value=None)

    monkeypatch.setattr(main, "get_ticket_by_id", mocked_get)

    response = client.get("/tickets/999")

    assert response.status_code == 404
    assert response.json()["detail"] == "Ticket not found."


def test_mocked_post_ticket_creation(
    client,
    logged_in_user,
    monkeypatch
):
    fake_ticket = make_fake_ticket()

    mocked_create = MagicMock(return_value=fake_ticket)

    monkeypatch.setattr(main, "create_ticket", mocked_create)

    response = client.post(
        "/tickets",
        json={
            "title": "Mocked support ticket",
            "description": "Testing ticket creation with MagicMock.",
            "category": "Technical",
            "priority": "High"
        }
    )

    assert response.status_code == 201
    assert response.json()["id"] == 1

    mocked_create.assert_called_once()


def test_mocked_database_function_exception(
    client,
    logged_in_user,
    monkeypatch
):
    mocked_get = MagicMock(
        side_effect=RuntimeError("Simulated database failure")
    )

    monkeypatch.setattr(main, "get_user_tickets", mocked_get)

    # Use a client that returns HTTP 500 instead of
    # re-raising the simulated server exception.
    error_client = TestClient(
        client.app,
        raise_server_exceptions=False
    )

    error_client.cookies.update(client.cookies)

    response = error_client.get("/tickets")

    assert response.status_code == 500
    assert response.json()["detail"] == "An unexpected server error occurred."

    mocked_get.assert_called_once()


def test_crud_get_user_tickets_with_magicmock():
    db = MagicMock()
    fake_ticket = make_fake_ticket()

    db.query.return_value.filter.return_value.order_by.return_value.all.return_value = [
        fake_ticket
    ]

    result = get_user_tickets(db, user_id=1)

    assert len(result) == 1
    assert result[0].id == 1
    db.query.assert_called_once()


def test_crud_get_ticket_by_id_with_magicmock():
    db = MagicMock()
    fake_ticket = make_fake_ticket()

    db.query.return_value.filter.return_value.first.return_value = fake_ticket

    result = get_ticket_by_id(db, ticket_id=1)

    assert result.id == 1


def test_crud_create_ticket_with_magicmock():
    db = MagicMock()

    ticket_data = TicketCreate(
        title="Mock ticket",
        description="Created using a mocked database.",
        category="General",
        priority="Low"
    )

    result = create_ticket(
        db,
        ticket_data,
        user_id=5
    )

    db.add.assert_called_once()
    db.commit.assert_called_once()
    db.refresh.assert_called_once()

    added_ticket = db.add.call_args[0][0]

    assert added_ticket.user_id == 5
    assert added_ticket.title == "Mock ticket"


# --------------------------------------------------
# ADDITIONAL EXCEPTION-HANDLING TESTS
# --------------------------------------------------


def test_exception_during_ticket_creation(
    client,
    logged_in_user,
    monkeypatch
):
    mocked_create = MagicMock(
        side_effect=RuntimeError("Simulated ticket creation failure")
    )

    monkeypatch.setattr(main, "create_ticket", mocked_create)

    error_client = TestClient(
        client.app,
        raise_server_exceptions=False
    )
    error_client.cookies.update(client.cookies)

    response = error_client.post(
        "/tickets",
        json={
            "title": "Exception test ticket",
            "description": "Testing ticket creation failure.",
            "category": "Technical",
            "priority": "Medium"
        }
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "An unexpected server error occurred."
    )

    mocked_create.assert_called_once()


def test_exception_during_ticket_update(
    client,
    logged_in_user,
    monkeypatch
):
    create_response = client.post(
        "/tickets",
        json={
            "title": "Ticket for update exception",
            "description": "This ticket is used to test update failure.",
            "category": "General",
            "priority": "Low"
        }
    )

    assert create_response.status_code == 201
    ticket_id = create_response.json()["id"]

    mocked_update = MagicMock(
        side_effect=RuntimeError("Simulated ticket update failure")
    )

    monkeypatch.setattr(main, "update_ticket", mocked_update)

    error_client = TestClient(
        client.app,
        raise_server_exceptions=False
    )
    error_client.cookies.update(client.cookies)

    response = error_client.put(
        f"/tickets/{ticket_id}",
        json={
            "title": "Updated ticket",
            "description": "Testing update exception handling.",
            "category": "General",
            "priority": "High"
        }
    )

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "An unexpected server error occurred."
    )

    mocked_update.assert_called_once()


def test_exception_during_ticket_deletion(
    client,
    logged_in_user,
    monkeypatch
):
    create_response = client.post(
        "/tickets",
        json={
            "title": "Ticket for deletion exception",
            "description": "This ticket is used to test deletion failure.",
            "category": "Technical",
            "priority": "Medium"
        }
    )

    assert create_response.status_code == 201
    ticket_id = create_response.json()["id"]

    mocked_delete = MagicMock(
        side_effect=RuntimeError("Simulated ticket deletion failure")
    )

    monkeypatch.setattr(main, "delete_ticket", mocked_delete)

    error_client = TestClient(
        client.app,
        raise_server_exceptions=False
    )
    error_client.cookies.update(client.cookies)

    response = error_client.delete(f"/tickets/{ticket_id}")

    assert response.status_code == 500
    assert response.json()["detail"] == (
        "An unexpected server error occurred."
    )

    mocked_delete.assert_called_once()


def test_database_dependency_failure(
    client,
    logged_in_user
):
    def failing_database():
        raise RuntimeError("Simulated database dependency failure")

    client.app.dependency_overrides[get_db] = failing_database

    error_client = TestClient(
        client.app,
        raise_server_exceptions=False
    )
    error_client.cookies.update(client.cookies)

    try:
        response = error_client.get("/tickets")

        assert response.status_code == 500
        assert response.json()["detail"] == (
            "An unexpected server error occurred."
        )

    finally:
        client.app.dependency_overrides.pop(get_db, None)
