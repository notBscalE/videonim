"""
Settings for the db-connect service.

All values come from environment variables — nothing is hardcoded.
Required vars: DB_HOST, DB_USER, DB_PASSWORD, SERVICE_TOKEN.
"""

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    db_host: str
    db_port: int
    db_name: str
    db_user: str
    db_password: str
    service_token: str  # X-Service-Token value expected on every inbound request
    log_level: str


_cached: Settings | None = None


def get_settings() -> Settings:
    global _cached
    if _cached is not None:
        return _cached

    missing: list[str] = []

    def _require(key: str) -> str:
        val = os.environ.get(key, "").strip()
        if not val:
            missing.append(key)
        return val

    db_password = _require("DB_PASSWORD")
    service_token = _require("SERVICE_TOKEN")

    if missing:
        raise EnvironmentError(
            f"Missing required environment variable(s): {', '.join(missing)}"
        )

    _cached = Settings(
        db_host=os.environ.get("DB_HOST", "localhost"),
        db_port=int(os.environ.get("DB_PORT", "3306")),
        db_name=os.environ.get("DB_NAME", "videonim"),
        db_user=os.environ.get("DB_USER", "videonim"),
        db_password=db_password,
        service_token=service_token,
        log_level=os.environ.get("LOG_LEVEL", "INFO").upper(),
    )
    return _cached


def reset_settings_cache() -> None:
    global _cached
    _cached = None
