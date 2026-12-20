def auth(token):
    return {"Authorization": f"Bearer {token}"}


def test_tc05_alice_cannot_read_bob_note(client, token_alice, bob_note_id):
    r = client.get(f"/notes/{bob_note_id}", headers=auth(token_alice))
    assert r.status_code in (403, 404)


def test_tc06_alice_cannot_update_bob_note(client, token_alice, bob_note_id):
    payload = {"title": "hacked", "content": "hacked"}
    r = client.put(f"/notes/{bob_note_id}", headers=auth(token_alice), json=payload)
    assert r.status_code != 422, r.text
    assert r.status_code in (403, 404)


def test_tc07_alice_cannot_delete_bob_note(client, token_alice, bob_note_id):
    r = client.delete(f"/notes/{bob_note_id}", headers=auth(token_alice))
    assert r.status_code in (403, 404)


def test_tc14_alice_can_update_own_note(client, token_alice, alice_note_id):
    payload = {"title": "updated", "content": "my note"}
    r = client.put(f"/notes/{alice_note_id}", headers=auth(token_alice), json=payload)
    assert r.status_code == 200, r.text
