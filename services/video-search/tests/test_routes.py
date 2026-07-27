"""Integration-style tests for video-search routes (fxTwitter API is mocked)."""

import pytest
from fastapi.testclient import TestClient

from video_search.main import create_app


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("SERVICE_TOKEN", "test-token")
    app = create_app()
    with TestClient(app) as c:
        yield c


TOKEN = "test-token"
HEADERS = {"X-Service-Token": TOKEN}


# ── /validate-tags ─────────────────────────────────────────────────────────────


def test_validate_tags_ok(client):
    resp = client.post("/validate-tags", json={"tags": ["Hello", "  World  "]}, headers=HEADERS)
    assert resp.status_code == 200
    assert resp.json() == {"tags": ["hello", "world"]}


def test_validate_tags_too_long(client):
    resp = client.post("/validate-tags", json={"tags": ["a" * 31]}, headers=HEADERS)
    assert resp.status_code == 422


def test_validate_tags_no_token(client):
    resp = client.post("/validate-tags", json={"tags": ["ok"]})
    assert resp.status_code == 403


# ── /resolve ───────────────────────────────────────────────────────────────────


def test_resolve_invalid_url(client):
    resp = client.post("/resolve", json={"url": "https://example.com/nottwitter"}, headers=HEADERS)
    assert resp.status_code == 422


def test_resolve_api_failure_fallback(client, monkeypatch):
    """When the fxTwitter API fails, the endpoint returns the constructed fallback URL."""
    import video_search.routes.resolve as routes_mod

    async def _fake_resolve(parsed, http, timeout=30):
        return parsed.base_url + "/video/1"

    monkeypatch.setattr(routes_mod, "resolve_embed_url", _fake_resolve)

    resp = client.post(
        "/resolve",
        json={"url": "https://x.com/jack/status/20"},
        headers=HEADERS,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["author"] == "jack"
    assert data["tweet_id"] == "20"
    assert data["embed_url"] == "https://x.com/jack/status/20/video/1"


def test_resolve_direct_video(client, monkeypatch):
    """When the fxTwitter API returns a direct video, that URL is used."""
    import video_search.routes.resolve as routes_mod

    async def _fake_resolve(parsed, http, timeout=30):
        return "https://x.com/jack/status/20/video/1"

    monkeypatch.setattr(routes_mod, "resolve_embed_url", _fake_resolve)

    resp = client.post(
        "/resolve",
        json={"url": "https://x.com/jack/status/20"},
        headers=HEADERS,
    )
    assert resp.status_code == 200
    assert resp.json()["embed_url"] == "https://x.com/jack/status/20/video/1"
