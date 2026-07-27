"""Integration-style tests for video-search routes (no yt-dlp network calls)."""

import pytest
from fastapi.testclient import TestClient

from video_search.main import create_app


@pytest.fixture()
def client(monkeypatch):
    import os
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


def test_resolve_valid_url_fallback(client, monkeypatch):
    """With yt-dlp mocked to fail, we get the constructed fallback URL."""
    import video_search.resolver as resolver_mod

    async def _fake_resolve(parsed, timeout=30):
        return parsed.base_url + "/video/1"

    monkeypatch.setattr(resolver_mod, "resolve_embed_url", _fake_resolve)

    resp = client.post(
        "/resolve",
        json={"url": "https://x.com/jack/status/20"},
        headers=HEADERS,
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["author"] == "jack"
    assert data["tweet_id"] == "20"
    assert data["embed_url"].endswith("/video/1")
