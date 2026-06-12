def test_root_returns_app_metadata(client):
    response = client.get("/")

    assert response.status_code == 200
    data = response.json()
    assert data["app"] == "DocMind AI"
    assert data["version"]
