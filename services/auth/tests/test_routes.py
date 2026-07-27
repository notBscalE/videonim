"""Route-level tests for the auth service (db-connect mocked via monkeypatch)."""

import pytest
from fastapi.testclient import TestClient

from auth_service.security import PasswordAuthProvider

_SETTINGS_ENV = {
    "SERVICE_TOKEN": "test-token",
    "DB_CONNECT_URL": "http://localhost:8002",
    "DB_CONNECT_SERVICE_TOKEN": "test-db-token",
    "JWT_SECRET": "test-secret-that-is-at-least-32-chars-long",
    "JWT_ALGORITHM": "HS256",
    "JWT_EXPIRES_MINUTES": "60",
    "JWT_ISSUER": "videonim-test",
}

TOKEN = "test-token"
HEADERS = {"X-Service-Token": TOKEN}


class FakeDb:
    def __init__(self):
        self._users: dict[str, dict] = {}
        self._next_id = 1

    async def get_user_by_username(self, username: str) -> dict | None:
        return self._users.get(username)

    async def create_user(self, username: str, password_hash: str) -> dict:
        uid = self._next_id
        self._next_id += 1
        user = {"id": uid, "username": username, "password_hash": password_hash}
        self._users[username] = user
        return user


@pytest.fixture()
def client(monkeypatch):
    for k, v in _SETTINGS_ENV.items():
        monkeypatch.setenv(k, v)

    from auth_service import config
    config.reset_settings_cache()

    # Replace DbConnectClient in main with one that returns FakeDb
    import auth_service.main as main_mod
    import auth_service.client as client_mod

    fake_db = FakeDb()

    # Patch DbConnectClient so the lifespan gets our fake
    original_cls = client_mod.DbConnectClient
    monkeypatch.setattr(client_mod, "DbConnectClient", lambda *args, **kwargs: fake_db)
    monkeypatch.setattr(main_mod, "DbConnectClient", lambda *args, **kwargs: fake_db)

    from auth_service.main import create_app
    app = create_app()

    with TestClient(app, raise_server_exceptions=True) as c:
        yield c, fake_db


def test_register_and_login(client):
    c, _ = client
    r = c.post("/register", json={"username": "alice", "password": "password123"}, headers=HEADERS)
    assert r.status_code == 201
    assert r.json()["username"] == "alice"

    r = c.post("/login", json={"username": "alice", "password": "password123"}, headers=HEADERS)
    assert r.status_code == 200
    assert "access_token" in r.json()


def test_login_wrong_password(client):
    c, _ = client
    c.post("/register", json={"username": "bob", "password": "rightpass1"}, headers=HEADERS)
    r = c.post("/login", json={"username": "bob", "password": "wrongpass"}, headers=HEADERS)
    assert r.status_code == 401


def test_register_duplicate(client):
    c, _ = client
    payload = {"username": "carol", "password": "password123"}
    c.post("/register", json=payload, headers=HEADERS)
    r = c.post("/register", json=payload, headers=HEADERS)
    assert r.status_code == 409


def test_no_service_token_rejected(client):
    c, _ = client
    r = c.post("/register", json={"username": "eve", "password": "password123"})
    assert r.status_code == 403
