"""
video-search service entry point.

Exposes:
  POST /resolve         — validate X URL + resolve embeddable /video/1 URL
  POST /validate-tags   — normalize and validate tag list
  GET  /health          — liveness probe (no auth required)
"""

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

import httpx
from fastapi import FastAPI

from video_search.config import get_settings
from video_search.routes.resolve import router as resolve_router


@asynccontextmanager
async def _lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    app.state.settings = settings
    logging.basicConfig(level=settings.log_level)
    # Shared httpx client for fxTwitter API calls (connection pooling, keep-alive).
    async with httpx.AsyncClient() as http:
        app.state.http = http
        yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="videonim-video-search",
        version="1.0.0",
        docs_url=None,
        redoc_url=None,
        lifespan=_lifespan,
    )

    app.include_router(resolve_router)

    @app.get("/health", include_in_schema=False)
    async def health() -> dict:
        return {"status": "ok"}

    return app
