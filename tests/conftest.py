import os

# Testy używają osobnej bazy, żeby nie psuć danych do demo
os.environ.setdefault("DATABASE_URL", "sqlite:///./data/test.db")

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.seed import seed


@pytest.fixture
def client():
    seed(reset=True)  # świeża baza przed każdym testem
    with TestClient(app) as c:
        yield c


def login(client, username, password):
    r = client.post("/auth/login", data={"username": username, "password": password})
    assert r.status_code == 200, r.text
    return r.json()["access_token"]


def auth(token):
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture
def token_alice(client):
    return login(client, "alice", "alice123")


@pytest.fixture
def token_bob(client):
    return login(client, "bob", "bob123")


@pytest.fixture
def token_admin(client):
    return login(client, "admin", "admin123")


@pytest.fixture
def alice_note_id(client, token_alice):
    return client.get("/notes", headers=auth(token_alice)).json()[0]["id"]


@pytest.fixture
def bob_note_id(client, token_bob):
    return client.get("/notes", headers=auth(token_bob)).json()[0]["id"]


@pytest.fixture
def bob_user_id(client, token_bob):
    return client.get("/users/me", headers=auth(token_bob)).json()["id"]
