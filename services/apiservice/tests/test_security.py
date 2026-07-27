"""Unit tests for apiservice JWT verification."""

import datetime

import jwt as pyjwt
import pytest
from fastapi import FastAPI
from fastapi.testclient import TestClient

from apiservice.security import require_auth

_SECRET = "test-secret"
_ALG = "HS256"
_ISSUER = "videonim-test"


def _make_token(user_id: int = 1, *, expired: bool = False, wrong_issuer: bool = False) -> str:
    now = datetime.datetime.now(tz=datetime.timezone.utc)
    exp = now - datetime.timedelta(hours=1) if expired else now + datetime.timedelta(hours=1)
    return pyjwt.encode(
        {
            "sub": str(user_id),
            "username": "alice",
            "iss": "wrong" if wrong_issuer else _ISSUER,
            "iat": now,
            "exp": exp,
        },
        _SECRET,
        algorithm=_ALG,
    )


@pytest.fixture()
def app():
    """Minimal FastAPI app with require_auth dependency."""
    from unittest.mock import MagicMock
    from apiservice.config import Settings

    _app = FastAPI()
    settings = MagicMock(spec=Settings)
    settings.jwt_secret = _SECRET
    settings.jwt_algorithm = _ALG
    settings.jwt_issuer = _ISSUER
    _app.state.settings = settings

    @_app.get("/protected")
    async def protected(user_id: int = pytest.importorskip("fastapi").Depends(require_auth)):
        return {"user_id": user_id}

    return _app


@pytest.fixture()
def client(app):
    with TestClient(app) as c:
        yield c


def test_valid_token(client):
    token = _make_token(42)
    r = client.get("/protected", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 200
    assert r.json()["user_id"] == 42


def test_expired_token(client):
    token = _make_token(expired=True)
    r = client.get("/protected", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 401


def test_wrong_issuer(client):
    token = _make_token(wrong_issuer=True)
    r = client.get("/protected", headers={"Authorization": f"Bearer {token}"})
    assert r.status_code == 401


def test_missing_header(client):
    r = client.get("/protected")
    assert r.status_code == 401


def test_malformed_header(client):
    r = client.get("/protected", headers={"Authorization": "Token abc"})
    assert r.status_code == 401
