from tests.conftest import RESUME, auth_headers


def apply(client, headers, vacancy_id, message="Salom"):
    return client.post("/applications", json={"vacancy_id": vacancy_id, "message": message},
                       headers=headers)


def test_apply_requires_resume(client, seeker_headers, vacancy):
    assert apply(client, seeker_headers, vacancy["id"]).status_code == 400


def test_apply_success_and_duplicate(client, seeker_headers, vacancy):
    client.put("/resumes/me", json=RESUME, headers=seeker_headers)
    first = apply(client, seeker_headers, vacancy["id"])
    assert first.status_code == 201
    assert first.json()["status"] == "new"
    assert apply(client, seeker_headers, vacancy["id"]).status_code == 409


def test_apply_to_missing_or_closed_vacancy(client, seeker_headers, employer_headers, vacancy):
    client.put("/resumes/me", json=RESUME, headers=seeker_headers)
    assert apply(client, seeker_headers, 9999).status_code == 404
    client.post(f"/vacancies/{vacancy['id']}/close", headers=employer_headers)
    assert apply(client, seeker_headers, vacancy["id"]).status_code == 404


def test_employer_cannot_apply(client, employer_headers, vacancy):
    assert apply(client, employer_headers, vacancy["id"]).status_code == 403


def test_my_applications(client, seeker_headers, vacancy):
    client.put("/resumes/me", json=RESUME, headers=seeker_headers)
    apply(client, seeker_headers, vacancy["id"])
    response = client.get("/applications/mine", headers=seeker_headers)
    assert response.status_code == 200
    assert len(response.json()) == 1
    assert response.json()[0]["vacancy"]["company"]["name"] == "TechUz"


def test_employer_sees_and_changes_status_with_notification(client, seeker_headers, employer_headers, vacancy):
    client.put("/resumes/me", json=RESUME, headers=seeker_headers)
    app_id = apply(client, seeker_headers, vacancy["id"]).json()["id"]

    incoming = client.get(f"/applications/vacancy/{vacancy['id']}", headers=employer_headers)
    assert incoming.status_code == 200
    assert incoming.json()[0]["seeker"]["resume"]["city"] == "Toshkent"

    changed = client.patch(f"/applications/{app_id}/status", json={"status": "accepted"},
                           headers=employer_headers)
    assert changed.status_code == 200
    assert changed.json()["status"] == "accepted"

    notes = client.get("/notifications", headers=seeker_headers).json()
    assert notes["unread_count"] == 1
    assert "qabul qilindi" in notes["items"][0]["message"]

    note_id = notes["items"][0]["id"]
    assert client.post(f"/notifications/{note_id}/read", headers=seeker_headers).json()["is_read"] is True
    client.post("/notifications/read-all", headers=seeker_headers)
    assert client.get("/notifications", headers=seeker_headers).json()["unread_count"] == 0


def test_same_status_creates_no_notification(client, seeker_headers, employer_headers, vacancy):
    client.put("/resumes/me", json=RESUME, headers=seeker_headers)
    app_id = apply(client, seeker_headers, vacancy["id"]).json()["id"]
    client.patch(f"/applications/{app_id}/status", json={"status": "new"}, headers=employer_headers)
    assert client.get("/notifications", headers=seeker_headers).json()["unread_count"] == 0


def test_other_employer_cannot_see_or_change(client, seeker_headers, vacancy):
    client.put("/resumes/me", json=RESUME, headers=seeker_headers)
    app_id = apply(client, seeker_headers, vacancy["id"]).json()["id"]
    other = auth_headers(client, "hr2@example.com", "employer")
    assert client.get(f"/applications/vacancy/{vacancy['id']}", headers=other).status_code == 404
    assert client.patch(f"/applications/{app_id}/status", json={"status": "rejected"},
                        headers=other).status_code == 404


def test_seeker_cannot_view_vacancy_applications(client, seeker_headers, vacancy):
    assert client.get(f"/applications/vacancy/{vacancy['id']}", headers=seeker_headers).status_code == 403