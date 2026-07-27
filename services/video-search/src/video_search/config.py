"""Settings for the video-search service (env vars only)."""

import os
from dataclasses import dataclass

_cached: "Settings | None" = None


@dataclass(frozen=True)
class Settings:
    service_token: str
    log_level: str
    # yt-dlp timeout in seconds for video extraction
    resolve_timeout: int


def get_settings() -> "Settings":
    global _cached
    if _cached is not None:
        return _cached

    token = os.environ.get("SERVICE_TOKEN", "").strip()
    if not token:
        raise EnvironmentError("Missing required environment variable: SERVICE_TOKEN")

    _cached = Settings(
        service_token=token,
        log_level=os.environ.get("LOG_LEVEL", "INFO").upper(),
        resolve_timeout=int(os.environ.get("RESOLVE_TIMEOUT", "30")),
    )
    return _cached


def reset_settings_cache() -> None:
    global _cached
    _cached = None
