"""Settings for the apiservice (env vars only)."""

import os
from dataclasses import dataclass, field

_cached: "Settings | None" = None


@dataclass(frozen=True)
class Settings:
    auth_url: str
    db_connect_url: str
    video_search_url: str
    auth_service_token: str
    db_connect_service_token: str
    video_search_service_token: str
    jwt_secret: str
    jwt_algorithm: str
    jwt_issuer: str
    cors_origins: list[str]
    log_level: str


def get_settings() -> "Settings":
    global _cached
    if _cached is not None:
        return _cached

    missing: list[str] = []

    def _require(name: str) -> str:
        val = os.environ.get(name, "").strip()
        if not val:
            missing.append(name)
        return val

    auth_url = _require("AUTH_URL")
    db_connect_url = _require("DB_CONNECT_URL")
    video_search_url = _require("VIDEO_SEARCH_URL")
    auth_service_token = _require("AUTH_SERVICE_TOKEN")
    db_connect_service_token = _require("DB_CONNECT_SERVICE_TOKEN")
    video_search_service_token = _require("VIDEO_SEARCH_SERVICE_TOKEN")
    jwt_secret = _require("JWT_SECRET")

    if missing:
        raise EnvironmentError(
            f"Missing required environment variables: {', '.join(missing)}"
        )

    raw_origins = os.environ.get("CORS_ORIGINS", "").strip()
    cors_origins = [o.strip() for o in raw_origins.split(",") if o.strip()] if raw_origins else []

    _cached = Settings(
        auth_url=auth_url,
        db_connect_url=db_connect_url,
        video_search_url=video_search_url,
        auth_service_token=auth_service_token,
        db_connect_service_token=db_connect_service_token,
        video_search_service_token=video_search_service_token,
        jwt_secret=jwt_secret,
        jwt_algorithm=os.environ.get("JWT_ALGORITHM", "HS256"),
        jwt_issuer=os.environ.get("JWT_ISSUER", "videonim"),
        cors_origins=cors_origins,
        log_level=os.environ.get("LOG_LEVEL", "INFO").upper(),
    )
    return _cached


def reset_settings_cache() -> None:
    global _cached
    _cached = None
