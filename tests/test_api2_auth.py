import base64
import json


def auth(token):
    return {"Authorization": f"Bearer {token}"}


def _b64url(data: bytes) -> str:
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode()


def test_tc03_tampered_signature_rejected(client, token_alice, alice_note_id):
    parts = token_alice.split(".")
    assert len(parts) == 3
    forged = f"{parts[0]}.{parts[1]}.invalidsignature"
    r = client.get(f"/notes/{alice_note_id}", headers=auth(forged))
    assert r.status_code == 401


def test_tc04_alg_none_token_rejected(client, alice_note_id):
    header = _b64url(json.dumps({"alg": "none", "typ": "JWT"}).encode())
    payload = _b64url(json.dumps({"sub": "admin", "role": "admin"}).encode())
    token_none = f"{header}.{payload}."
    r = client.get(f"/notes/{alice_note_id}", headers=auth(token_none))
    assert r.status_code == 401
