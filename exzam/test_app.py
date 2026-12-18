from app import create_app


def valid_payload():
    return {
        "title": "  Помилка   доставки ",
        "description": "  Пошкоджене   пакування ",
        "severity": " 3,0 ",
        "location": " Склад № 2 ",
    }


def setup_client():
    app = create_app()
    app.config["TESTING"] = True
    return app.test_client()


def test_create_normalizes_data_and_returns_201():
    client = setup_client()
    response = client.post("/incidents", json=valid_payload())
    assert response.status_code == 201
    data = response.get_json()
    assert data["title"] == "Помилка доставки"
    assert data["description"] == "Пошкоджене пакування"
    assert data["severity"] == 3
    assert data["location"] == "Склад № 2"


def test_validation_error_returns_400_and_names_field():
    client = setup_client()
    payload = valid_payload()
    payload["severity"] = "дуже висока"
    response = client.post("/incidents", json=payload)
    assert response.status_code == 400
    assert "severity" in response.get_json()["fields"]


def test_missing_incident_returns_404():
    client = setup_client()
    response = client.get("/incidents/999")
    assert response.status_code == 404


def test_missing_json_body_returns_400():
    client = setup_client()
    response = client.post("/incidents", data="not json", content_type="text/plain")
    assert response.status_code == 400


def test_list_and_delete_incident():
    client = setup_client()
    created = client.post("/incidents", json=valid_payload()).get_json()
    incident_id = created["id"]
    assert len(client.get("/incidents").get_json()) == 1
    assert client.delete(f"/incidents/{incident_id}").status_code == 200
    assert client.get(f"/incidents/{incident_id}").status_code == 404
