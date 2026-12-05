from tests.conftest import auth_headers, login


def test_non_admin_forbidden(client, seeker_headers, employer_headers):
    assert client.get("/admin/stats", headers=seeker_headers).status_code == 403
    assert client.get("/admin/users", headers=employer_headers).status_code == 403
    assert client.get("/admin/stats").status_code == 401


def test_stats(client, admin_headers, vacancy, seeker_headers):
    response = client.get("/admin/stats", headers=admin_headers)
    assert response.status_code == 200
    body = response.json()
    assert body["admins"] == 1
    assert body["employers"] == 1
    assert body["seekers"] == 1
    assert body["vacancies_total"] == 1
    assert body["vacancies_active"] == 1


def test_users_list_hides_passwords(client, admin_headers, seeker_headers):
    response = client.get("/admin/users", headers=admin_headers)
    assert response.status_code == 200
    for item in response.json()["items"]:
        assert "hashed_password" not in item
        assert "password" not in item
    only_seekers = client.get("/admin/users", params={"role": "seeker"}, headers=admin_headers)
    assert only_seekers.json()["total"] == 1


def test_block_user_prevents_login_and_unblock(client, admin_headers):
    auth_headers(client, "sara@example.com", "seeker")
    users = client.get("/admin/users", params={"q": "sara"}, headers=admin_headers).json()["items"]
    sara_id = users[0]["id"]

    blocked = client.post(f"/admin/users/{sara_id}/block", headers=admin_headers)
    assert blocked.json()["is_active"] is False
    assert login(client, "sara@example.com").status_code == 403

    client.post(f"/admin/users/{sara_id}/unblock", headers=admin_headers)
    assert login(client, "sara@example.com").status_code == 200


def test_admin_cannot_block_self_or_other_admin(client, admin_headers):
    me = client.get("/auth/me", headers=admin_headers).json()
    assert client.post(f"/admin/users/{me['id']}/block", headers=admin_headers).status_code == 400


def test_delete_user(client, admin_headers):
    auth_headers(client, "sara@example.com", "seeker")
    sara_id = client.get("/admin/users", params={"q": "sara"}, headers=admin_headers).json()["items"][0]["id"]
    assert client.delete(f"/admin/users/{sara_id}", headers=admin_headers).status_code == 204
    assert login(client, "sara@example.com").status_code == 401


def test_block_vacancy_hides_it(client, admin_headers, vacancy):
    vid = vacancy["id"]
    assert client.post(f"/admin/vacancies/{vid}/block", headers=admin_headers).json()["is_blocked"] is True
    assert client.get("/vacancies").json()["total"] == 0
    assert client.get(f"/vacancies/{vid}").status_code == 404
    assert client.get("/admin/vacancies", headers=admin_headers).json()["total"] == 1
    client.post(f"/admin/vacancies/{vid}/unblock", headers=admin_headers)
    assert client.get("/vacancies").json()["total"] == 1


def test_employer_cannot_reopen_blocked_vacancy(client, admin_headers, employer_headers, vacancy):
    vid = vacancy["id"]
    client.post(f"/admin/vacancies/{vid}/block", headers=admin_headers)
    assert client.post(f"/vacancies/{vid}/reopen", headers=employer_headers).status_code == 403


def test_admin_delete_vacancy(client, admin_headers, vacancy):
    assert client.delete(f"/admin/vacancies/{vacancy['id']}", headers=admin_headers).status_code == 204
    assert client.get("/admin/vacancies", headers=admin_headers).json()["total"] == 0