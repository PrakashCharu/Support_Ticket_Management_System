
import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from database import Base, get_db
from main import app
from models import User
from auth import hash_password
from cache import clear_all_cache


# --------------------------------------------------
# SEPARATE TEST DATABASE
# --------------------------------------------------

TEST_DATABASE_URL = "sqlite://"

test_engine = create_engine(
    TEST_DATABASE_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool
)

TestingSessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=test_engine
)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


# --------------------------------------------------
# PYTEST FIXTURES
# --------------------------------------------------

@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=test_engine)

    db = TestingSessionLocal()

    yield db

    db.close()
    Base.metadata.drop_all(bind=test_engine)


@pytest.fixture
def client(db_session):
    app.dependency_overrides[get_db] = override_get_db

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()


@pytest.fixture
def create_user(db_session):
    def _create_user(
        name="Test User",
        email="user@example.com",
        password="Password123",
        role="user"
    ):
        user = User(
            name=name,
            email=email,
            password=hash_password(password),
            role=role,
            is_active=True
        )

        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)

        return user

    return _create_user


@pytest.fixture
def logged_in_user(client):
    client.post(
        "/register",
        json={
            "name": "Test User",
            "email": "user@example.com",
            "password": "Password123"
        }
    )

    response = client.post(
        "/login",
        json={
            "email": "user@example.com",
            "password": "Password123"
        }
    )

    assert response.status_code == 200

    return response.json()["user"]


@pytest.fixture
def admin_client(client, create_user):
    create_user(
        name="Administrator",
        email="admin@example.com",
        password="AdminPassword123",
        role="admin"
    )

    response = client.post(
        "/login",
        json={
            "email": "admin@example.com",
            "password": "AdminPassword123"
        }
    )

    assert response.status_code == 200
    assert response.json()["user"]["role"] == "admin"

    return client


@pytest.fixture(autouse=True)
def reset_ticket_cache():
    clear_all_cache()
    yield
    clear_all_cache()
