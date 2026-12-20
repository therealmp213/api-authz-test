def auth(token):
    return {"Authorization": f"Bearer {token}"}


def test_tc09_mass_assignment_role_rejected(client, token_alice):
    r = client.patch(
        "/users/me",
        headers=auth(token_alice),
        json={"display_name": "Alice", "role": "admin"},
    )
    # W trybie poprawionym extra="forbid" daje 422; niezależnie od tego rola musi zostać "user"
    me = client.get("/users/me", headers=auth(token_alice))
    assert me.status_code == 200
    assert me.json().get("role") != "admin"
    assert r.status_code in (400, 422)


def test_tc10_no_password_hash_in_users_me(client, token_alice):
    r = client.get("/users/me", headers=auth(token_alice))
    assert r.status_code == 200
    body = r.json()
    assert "password_hash" not in body
    assert "hashed_password" not in body
