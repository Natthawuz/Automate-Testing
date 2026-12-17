"""API test ด้วย FastAPI TestClient"""


def create(client, url: str = "https://example.com"):
    return client.post("/api/links", json={"url": url})


def test_healthz_ok(client):
    res = client.get("/healthz")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "database": "ok"}


def test_create_link(client):
    res = create(client, "https://example.com")
    assert res.status_code == 201
    body = res.json()
    assert len(body["code"]) == 6
    assert body["short_url"] == f"https://sho.rt/{body['code']}"


def test_create_rejects_bad_url_with_422(client):
    res = create(client, "javascript:alert(1)")
    assert res.status_code == 422
    assert "http://" in res.json()["detail"]


def test_redirect_307_and_count_click(client):
    code = create(client, "https://example.com/hello").json()["code"]
    res = client.get(f"/{code}", follow_redirects=False)
    assert res.status_code == 307
    assert res.headers["location"] == "https://example.com/hello"
    info = client.get(f"/api/links/{code}")
    assert info.status_code == 200
    assert info.json()["clicks"] == 1


def test_unknown_code_is_404(client):
    assert client.get("/api/links/nope00").status_code == 404
    assert client.get("/nope00", follow_redirects=False).status_code == 404


def test_healthz_503_when_database_is_broken(client, tmp_path):
    client.app.state.service.repo.path = str(tmp_path)
    res = client.get("/healthz")
    assert res.status_code == 503
