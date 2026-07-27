"""
Typed HTTP clients for downstream services.

One AsyncClient per downstream service is created during app lifespan and
stored in app.state. Each client attaches the correct X-Service-Token header.
"""

import logging

import httpx
from fastapi import HTTPException

from apiservice.config import Settings

logger = logging.getLogger(__name__)


def _raise_for_downstream(resp: httpx.Response) -> None:
    """Surface downstream HTTP errors as appropriate FastAPI exceptions."""
    if resp.status_code < 400:
        return
    try:
        detail = resp.json().get("detail", resp.text)
    except Exception:
        detail = resp.text
    raise HTTPException(status_code=resp.status_code, detail=detail)


# ── Auth client ────────────────────────────────────────────────────────────────


class AuthClient:
    def __init__(self, settings: Settings, http: httpx.AsyncClient) -> None:
        self._base = settings.auth_url.rstrip("/")
        self._headers = {"X-Service-Token": settings.auth_service_token}
        self._http = http

    async def register(self, username: str, password: str) -> dict:
        resp = await self._http.post(
            f"{self._base}/register",
            json={"username": username, "password": password},
            headers=self._headers,
        )
        _raise_for_downstream(resp)
        return resp.json()

    async def login(self, username: str, password: str) -> dict:
        resp = await self._http.post(
            f"{self._base}/login",
            json={"username": username, "password": password},
            headers=self._headers,
        )
        _raise_for_downstream(resp)
        return resp.json()


# ── DB-connect client ──────────────────────────────────────────────────────────


class DbConnectClient:
    def __init__(self, settings: Settings, http: httpx.AsyncClient) -> None:
        self._base = settings.db_connect_url.rstrip("/")
        self._headers = {"X-Service-Token": settings.db_connect_service_token}
        self._http = http

    async def get_user(self, user_id: int) -> dict:
        resp = await self._http.get(
            f"{self._base}/users/{user_id}",
            headers=self._headers,
        )
        _raise_for_downstream(resp)
        return resp.json()

    async def list_links(self, user_id: int, q: str | None) -> list[dict]:
        params = {"user_id": user_id}
        if q:
            params["q"] = q
        resp = await self._http.get(
            f"{self._base}/links",
            params=params,
            headers=self._headers,
        )
        _raise_for_downstream(resp)
        return resp.json()

    async def create_link(
        self,
        user_id: int,
        url: str,
        author: str,
        tweet_id: str,
        embed_url: str,
        tags: list[str],
    ) -> dict:
        resp = await self._http.post(
            f"{self._base}/links",
            json={
                "user_id": user_id,
                "url": url,
                "author": author,
                "tweet_id": tweet_id,
                "embed_url": embed_url,
                "tags": tags,
            },
            headers=self._headers,
        )
        _raise_for_downstream(resp)
        return resp.json()

    async def update_link(self, link_id: int, user_id: int, tags: list[str]) -> dict:
        resp = await self._http.patch(
            f"{self._base}/links/{link_id}",
            json={"user_id": user_id, "tags": tags},
            headers=self._headers,
        )
        _raise_for_downstream(resp)
        return resp.json()

    async def delete_link(self, link_id: int, user_id: int) -> None:
        resp = await self._http.delete(
            f"{self._base}/links/{link_id}",
            params={"user_id": user_id},
            headers=self._headers,
        )
        _raise_for_downstream(resp)


# ── Video-search client ────────────────────────────────────────────────────────


class VideoSearchClient:
    def __init__(self, settings: Settings, http: httpx.AsyncClient) -> None:
        self._base = settings.video_search_url.rstrip("/")
        self._headers = {"X-Service-Token": settings.video_search_service_token}
        self._http = http

    async def resolve(self, url: str) -> dict:
        """Validate URL and resolve the embeddable /video/1 URL."""
        resp = await self._http.post(
            f"{self._base}/resolve",
            json={"url": url},
            headers=self._headers,
        )
        _raise_for_downstream(resp)
        return resp.json()

    async def validate_tags(self, tags: list[str]) -> list[str]:
        """Normalize and validate tags; return the normalized list."""
        resp = await self._http.post(
            f"{self._base}/validate-tags",
            json={"tags": tags},
            headers=self._headers,
        )
        _raise_for_downstream(resp)
        return resp.json()["tags"]
