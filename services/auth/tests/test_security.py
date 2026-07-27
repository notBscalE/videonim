"""Unit tests for auth_service.security (no network calls)."""

import pytest

from auth_service.config import Settings
from auth_service.security import PasswordAuthProvider


@pytest.fixture()
def settings():
    return Settings(
        service_token="test-token",
        db_connect_url="http://localhost:8002",
        db_connect_service_token="test-db-token",
        jwt_secret="test-secret",
        jwt_algorithm="HS256",
        jwt_expires_minutes=60,
        jwt_issuer="videonim-test",
        log_level="WARNING",
    )


@pytest.fixture()
def provider(settings):
    return PasswordAuthProvider(settings)


def test_hash_and_verify(provider):
    hashed = provider.hash_password("correct-horse-battery-staple")
    assert provider.verify_password("correct-horse-battery-staple", hashed)


def test_wrong_password_rejected(provider):
    hashed = provider.hash_password("secret123")
    assert not provider.verify_password("wrong", hashed)


def test_create_token_round_trips(provider, settings):
    import jwt as pyjwt

    token = provider.create_token(user_id=42, username="alice")
    payload = pyjwt.decode(
        token,
        settings.jwt_secret,
        algorithms=[settings.jwt_algorithm],
        issuer=settings.jwt_issuer,
    )
    assert payload["sub"] == "42"
    assert payload["username"] == "alice"
    assert payload["iss"] == settings.jwt_issuer
