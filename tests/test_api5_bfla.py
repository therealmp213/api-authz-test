def auth(token):
    return {"Authorization": f"Bearer {token}"}


def test_tc11_user_cannot_list_admin_users(client, token_alice):
    r = client.get("/admin/users", headers=auth(token_alice))
    assert r.status_code == 403


def test_tc12_user_cannot_delete_user(client, token_alice, bob_user_id):
    r = client.delete(f"/admin/users/{bob_user_id}", headers=auth(token_alice))
    assert r.status_code == 403
