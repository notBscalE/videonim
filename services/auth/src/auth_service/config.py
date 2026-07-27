"""Settings for the auth service (env vars only)."""

import os
from dataclasses import dataclass

_cached: "Settings | None" = None


@dataclass(frozen=True)
class Settings:
    service_token: str
    db_connect_url: str
    db_connect_service_token: str
    jwt_secret: str
    jwt_algorithm: str
    jwt_expires_minutes: int
    jwt_issuer: str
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

    service_token = _require("SERVICE_TOKEN")
    db_connect_url = _require("DB_CONNECT_URL")
    db_connect_service_token = _require("DB_CONNECT_SERVICE_TOKEN")
    jwt_secret = _require("JWT_SECRET")

    if missing:
        raise EnvironmentError(
            f"Missing required environment variables: {', '.join(missing)}"
        )

    _cached = Settings(
        service_token=service_token,
        db_connect_url=db_connect_url,
        db_connect_service_token=db_connect_service_token,
        jwt_secret=jwt_secret,
        jwt_algorithm=os.environ.get("JWT_ALGORITHM", "HS256"),
        jwt_expires_minutes=int(os.environ.get("JWT_EXPIRES_MINUTES", "120")),
        jwt_issuer=os.environ.get("JWT_ISSUER", "videonim"),
        log_level=os.environ.get("LOG_LEVEL", "INFO").upper(),
    )
    return _cached


def reset_settings_cache() -> None:
    global _cached
    _cached = None
