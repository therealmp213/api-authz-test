"""Testy dymne Osoby A: aplikacja działa i uprawniony dostęp jest możliwy
(w OBU trybach). Właściwy zestaw testów bezpieczeństwa pisze Osoba B."""
from tests.conftest import auth


def test_health(client):
    assert client.get("/health").json()["status"] == "ok"


def test_login_wrong_password(client):
    r = client.post("/auth/login", data={"username": "alice", "password": "zle"})
    assert r.status_code == 401


def test_no_token_is_rejected(client):
    assert client.get("/notes").status_code == 401


def test_alice_reads_own_note(client, token_alice, alice_note_id):
    r = client.get(f"/notes/{alice_note_id}", headers=auth(token_alice))
    assert r.status_code == 200


def test_admin_lists_users(client, token_admin):
    r = client.get("/admin/users", headers=auth(token_admin))
    assert r.status_code == 200 and len(r.json()) == 3


def test_alice_changes_display_name(client, token_alice):
    r = client.patch("/users/me", json={"display_name": "Ala"}, headers=auth(token_alice))
    assert r.status_code == 200 and r.json()["display_name"] == "Ala"
