import pytest
from fastapi.testclient import TestClient

AUTH_HEADERS = {"Authorization": "Bearer test-token"}


# ─── POST /shorten ────────────────────────────────────────────────────────────

class TestShorten:
    def test_creates_short_url(self, client: TestClient):
        resp = client.post("/shorten", json={"url": "https://example.com"})
        assert resp.status_code == 201
        data = resp.json()
        assert data["original_url"] == "https://example.com"
        assert len(data["short_id"]) >= 6
        assert data["access_count"] == 0

    def test_custom_alias(self, client: TestClient):
        resp = client.post("/shorten", json={"url": "https://example.com", "alias": "my-link"})
        assert resp.status_code == 201
        assert resp.json()["short_id"] == "my-link"

    def test_duplicate_alias_returns_409(self, client: TestClient):
        client.post("/shorten", json={"url": "https://a.com", "alias": "same"})
        resp = client.post("/shorten", json={"url": "https://b.com", "alias": "same"})
        assert resp.status_code == 409

    def test_invalid_url_returns_422(self, client: TestClient):
        resp = client.post("/shorten", json={"url": "not-a-url"})
        assert resp.status_code == 422

    def test_invalid_alias_returns_422(self, client: TestClient):
        resp = client.post("/shorten", json={"url": "https://example.com", "alias": "ab"})
        assert resp.status_code == 422

    def test_missing_url_returns_422(self, client: TestClient):
        resp = client.post("/shorten", json={})
        assert resp.status_code == 422


# ─── GET /{short_id} ──────────────────────────────────────────────────────────

class TestRedirect:
    def test_redirects_to_original(self, client: TestClient):
        create = client.post("/shorten", json={"url": "https://example.com"})
        short_id = create.json()["short_id"]

        resp = client.get(f"/{short_id}", follow_redirects=False)
        assert resp.status_code == 302
        assert resp.headers["location"] == "https://example.com"

    def test_increments_access_count(self, client: TestClient):
        create = client.post("/shorten", json={"url": "https://example.com"})
        short_id = create.json()["short_id"]

        client.get(f"/{short_id}", follow_redirects=False)
        client.get(f"/{short_id}", follow_redirects=False)

        meta = client.get(f"/api/links/{short_id}")
        assert meta.json()["access_count"] == 2

    def test_unknown_id_returns_404(self, client: TestClient):
        resp = client.get("/nonexistent", follow_redirects=False)
        assert resp.status_code == 404


# ─── GET /api/links/{short_id} ────────────────────────────────────────────────

class TestGetMetadata:
    def test_returns_metadata(self, client: TestClient):
        create = client.post("/shorten", json={"url": "https://example.com"})
        short_id = create.json()["short_id"]

        resp = client.get(f"/api/links/{short_id}")
        assert resp.status_code == 200
        data = resp.json()
        assert data["short_id"] == short_id
        assert data["original_url"] == "https://example.com"
        assert "created_at" in data

    def test_unknown_returns_404(self, client: TestClient):
        resp = client.get("/api/links/nope")
        assert resp.status_code == 404


# ─── DELETE /api/links/{short_id} ─────────────────────────────────────────────

class TestDeleteLink:
    def test_delete_requires_auth(self, client: TestClient):
        create = client.post("/shorten", json={"url": "https://example.com"})
        short_id = create.json()["short_id"]
        resp = client.delete(f"/api/links/{short_id}")
        assert resp.status_code == 401

    def test_delete_with_auth(self, client: TestClient):
        create = client.post("/shorten", json={"url": "https://example.com"})
        short_id = create.json()["short_id"]

        resp = client.delete(f"/api/links/{short_id}", headers=AUTH_HEADERS)
        assert resp.status_code == 204

        # confirm gone
        assert client.get(f"/api/links/{short_id}").status_code == 404

    def test_delete_unknown_returns_404(self, client: TestClient):
        resp = client.delete("/api/links/ghost", headers=AUTH_HEADERS)
        assert resp.status_code == 404


# ─── GET /api/links ───────────────────────────────────────────────────────────

class TestListLinks:
    def test_list_requires_auth(self, client: TestClient):
        resp = client.get("/api/links")
        assert resp.status_code == 401

    def test_list_returns_all(self, client: TestClient):
        for i in range(3):
            client.post("/shorten", json={"url": f"https://example{i}.com"})

        resp = client.get("/api/links", headers=AUTH_HEADERS)
        assert resp.status_code == 200
        data = resp.json()
        assert data["total"] == 3
        assert len(data["items"]) == 3

    def test_pagination(self, client: TestClient):
        for i in range(5):
            client.post("/shorten", json={"url": f"https://ex{i}.com"})

        resp = client.get("/api/links?page=1&per_page=2", headers=AUTH_HEADERS)
        data = resp.json()
        assert data["total"] == 5
        assert len(data["items"]) == 2
        assert data["pages"] == 3

    def test_invalid_token_returns_401(self, client: TestClient):
        resp = client.get("/api/links", headers={"Authorization": "Bearer wrong"})
        assert resp.status_code == 401


# ─── Rate limiting ────────────────────────────────────────────────────────────

class TestRateLimit:
    def test_rate_limit_enforced(self, client: TestClient, monkeypatch):
        from app.core import rate_limit, config
        # Set a tight limit just for this test
        rate_limit._limiter.max_requests = 2
        rate_limit._limiter._store.clear()

        for _ in range(2):
            r = client.post("/shorten", json={"url": "https://example.com"})
            assert r.status_code == 201

        r = client.post("/shorten", json={"url": "https://example.com"})
        assert r.status_code == 429

        # Restore
        rate_limit._limiter.max_requests = 1000
        rate_limit._limiter._store.clear()
