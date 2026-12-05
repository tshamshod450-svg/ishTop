from tests.conftest import COMPANY, VACANCY, RESUME


def test_vacancy_requires_company(client, employer_headers):
    response = client.post("/vacancies", json=VACANCY, headers=employer_headers)
    assert response.status_code == 400


def test_seeker_cannot_create_vacancy_or_company(client, seeker_headers):
    assert client.post("/vacancies", json=VACANCY, headers=seeker_headers).status_code == 403
    assert client.put("/companies/me", json=COMPANY, headers=seeker_headers).status_code == 403


def test_create_vacancy(client, vacancy):
    assert vacancy["status"] == "active"
    assert vacancy["company"]["name"] == "TechUz"


def test_salary_range_validation(client, employer_headers, vacancy):
    bad = {**VACANCY, "salary_min": 20000000, "salary_max": 10000000}
    assert client.post("/vacancies", json=bad, headers=employer_headers).status_code == 422


def test_city_or_remote_required(client, employer_headers, vacancy):
    bad = {k: v for k, v in VACANCY.items() if k != "city"}
    assert client.post("/vacancies", json=bad, headers=employer_headers).status_code == 422
    ok = {**bad, "is_remote": True}
    assert client.post("/vacancies", json=ok, headers=employer_headers).status_code == 201


def test_html_tags_are_stripped(client, employer_headers, vacancy):
    data = {**VACANCY, "title": "<script>alert(1)</script>Dasturchi"}
    response = client.post("/vacancies", json=data, headers=employer_headers)
    assert response.status_code == 201
    assert "<" not in response.json()["title"]
    assert "Dasturchi" in response.json()["title"]


def test_search_and_filters(client, employer_headers, vacancy):
    client.post(
        "/vacancies",
        json={**VACANCY, "title": "Sotuv menejeri", "city": "Samarqand", "industry": "Savdo",
              "salary_min": 4000000, "salary_max": None},
        headers=employer_headers,
    )
    assert client.get("/vacancies").json()["total"] == 2
    assert client.get("/vacancies", params={"q": "python"}).json()["total"] == 1
    assert client.get("/vacancies", params={"city": "Samarqand"}).json()["total"] == 1
    assert client.get("/vacancies", params={"industry": "IT"}).json()["total"] == 1
    assert client.get("/vacancies", params={"salary_from": 10000000}).json()["total"] == 1


def test_search_wildcards_are_escaped(client, vacancy):
    # '%' oddiy belgi sifatida qidiriladi, hamma narsani qaytarmaydi
    assert client.get("/vacancies", params={"q": "%"}).json()["total"] == 0


def test_sorting_and_pagination(client, employer_headers, vacancy):
    client.post("/vacancies", json={**VACANCY, "title": "Arzon ish", "salary_min": 1000000,
                                    "salary_max": 2000000}, headers=employer_headers)
    client.post("/vacancies", json={**VACANCY, "title": "Qimmat ish", "salary_min": 30000000,
                                    "salary_max": 40000000}, headers=employer_headers)
    desc = client.get("/vacancies", params={"sort": "salary_desc"}).json()["items"]
    assert desc[0]["title"] == "Qimmat ish"
    page = client.get("/vacancies", params={"page_size": 1, "page": 2}).json()
    assert len(page["items"]) == 1
    assert page["total"] == 3
    assert page["pages"] == 3


def test_close_hides_from_public_and_reopen(client, employer_headers, vacancy):
    vid = vacancy["id"]
    closed = client.post(f"/vacancies/{vid}/close", headers=employer_headers)
    assert closed.json()["status"] == "closed"
    assert client.get("/vacancies").json()["total"] == 0
    assert client.get(f"/vacancies/{vid}").status_code == 404
    mine = client.get("/vacancies/mine", headers=employer_headers).json()
    assert len(mine) == 1
    reopened = client.post(f"/vacancies/{vid}/reopen", headers=employer_headers)
    assert reopened.json()["status"] == "active"


def test_partial_update(client, employer_headers, vacancy):
    response = client.patch(f"/vacancies/{vacancy['id']}", json={"salary_max": 18000000},
                            headers=employer_headers)
    assert response.status_code == 200
    assert response.json()["salary_max"] == 18000000
    assert response.json()["title"] == vacancy["title"]


def test_other_employer_cannot_modify(client, vacancy):
    from tests.conftest import auth_headers
    other = auth_headers(client, "hr2@example.com", "employer")
    assert client.patch(f"/vacancies/{vacancy['id']}", json={"salary_max": 99},
                        headers=other).status_code == 404
    assert client.post(f"/vacancies/{vacancy['id']}/close", headers=other).status_code == 404


def test_resume_save_and_dedupe_skills(client, seeker_headers):
    assert client.get("/resumes/me", headers=seeker_headers).status_code == 404
    response = client.put("/resumes/me", json=RESUME, headers=seeker_headers)
    assert response.status_code == 200
    assert response.json()["skills"] == ["Python", "FastAPI"]
    assert client.get("/resumes/me", headers=seeker_headers).status_code == 200