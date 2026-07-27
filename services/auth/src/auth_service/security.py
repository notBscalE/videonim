"""
Password hashing and JWT issuance.

AuthProvider is the extension point for future X OIDC support:
  - PasswordAuthProvider: bcrypt hash/verify + PyJWT token creation (current)
  - XOIDCProvider: OAuth2/PKCE flow (future; select via AUTH_PROVIDER=x_oidc)
"""

import abc
import datetime
import logging

import bcrypt
import jwt

from auth_service.config import Settings

logger = logging.getLogger(__name__)

_BCRYPT_ROUNDS = 12


# ── Abstract base ──────────────────────────────────────────────────────────────


class AuthProvider(abc.ABC):
    @abc.abstractmethod
    def hash_password(self, plain: str) -> str:
        """Return a hashed representation of *plain*."""

    @abc.abstractmethod
    def verify_password(self, plain: str, hashed: str) -> bool:
        """Return True iff *plain* matches *hashed*."""

    @abc.abstractmethod
    def create_token(self, user_id: int, username: str) -> str:
        """Issue a signed access token for the given user."""


# ── Password-based implementation ─────────────────────────────────────────────


class PasswordAuthProvider(AuthProvider):
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def hash_password(self, plain: str) -> str:
        hashed = bcrypt.hashpw(plain.encode(), bcrypt.gensalt(rounds=_BCRYPT_ROUNDS))
        return hashed.decode()

    def verify_password(self, plain: str, hashed: str) -> bool:
        try:
            return bcrypt.checkpw(plain.encode(), hashed.encode())
        except Exception:
            return False

    def create_token(self, user_id: int, username: str) -> str:
        now = datetime.datetime.now(tz=datetime.timezone.utc)
        payload = {
            "sub": str(user_id),
            "username": username,
            "iss": self._settings.jwt_issuer,
            "iat": now,
            "exp": now + datetime.timedelta(minutes=self._settings.jwt_expires_minutes),
        }
        return jwt.encode(
            payload,
            self._settings.jwt_secret,
            algorithm=self._settings.jwt_algorithm,
        )


# ── Factory ────────────────────────────────────────────────────────────────────


def get_auth_provider(settings: Settings) -> AuthProvider:
    """Return the appropriate AuthProvider based on AUTH_PROVIDER env var."""
    import os

    provider_name = os.environ.get("AUTH_PROVIDER", "password").lower()
    if provider_name == "password":
        return PasswordAuthProvider(settings)
    # Future: elif provider_name == "x_oidc": return XOIDCProvider(settings)
    raise ValueError(f"Unknown AUTH_PROVIDER: {provider_name!r}")
