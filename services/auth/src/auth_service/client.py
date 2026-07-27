"""
HTTP client for db-connect calls made by the auth service.

Covers only the user-related endpoints the auth service needs.
"""

import logging

import httpx

from auth_service.config import Settings

logger = logging.getLogger(__name__)


class DbConnectClient:
    def __init__(self, settings: Settings, http: httpx.AsyncClient) -> None:
        self._base = settings.db_connect_url.rstrip("/")
        self._headers = {"X-Service-Token": settings.db_connect_service_token}
        self._http = http

    # ── User queries ───────────────────────────────────────────────────────────

    async def get_user_by_username(self, username: str) -> dict | None:
        """Return the full user row (including password_hash) or None."""
        resp = await self._http.get(
            f"{self._base}/users/by-username/{username}",
            headers=self._headers,
        )
        if resp.status_code == 404:
            return None
        resp.raise_for_status()
        return resp.json()

    async def create_user(self, username: str, password_hash: str) -> dict:
        """Create a new user and return the created row."""
        resp = await self._http.post(
            f"{self._base}/users",
            json={"username": username, "password_hash": password_hash},
            headers=self._headers,
        )
        resp.raise_for_status()
        return resp.json()
