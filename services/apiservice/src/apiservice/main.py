"""
apiservice entry point — API gateway for the videonim frontend.

Exposes:
  POST /api/auth/register
  POST /api/auth/login
  GET  /api/auth/me
  GET  /api/links
  POST /api/links
  PATCH /api/links/{id}
  DELETE /api/links/{id}
  GET  /api/healthz
"""

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

import httpx
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from apiservice.client import AuthClient, DbConnectClient, VideoSearchClient
from apiservice.config import get_settings
from apiservice.routes.auth import router as auth_router
from apiservice.routes.links import router as links_router


@asynccontextmanager
async def _lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    logging.basicConfig(level=settings.log_level)
    app.state.settings = settings

    # One pooled AsyncClient per downstream service
    async with (
        httpx.AsyncClient(base_url=settings.auth_url, timeout=15.0) as auth_http,
        httpx.AsyncClient(base_url=settings.db_connect_url, timeout=15.0) as db_http,
        httpx.AsyncClient(base_url=settings.video_search_url, timeout=45.0) as vs_http,
    ):
        app.state.auth = AuthClient(settings, auth_http)
        app.state.db = DbConnectClient(settings, db_http)
        app.state.video_search = VideoSearchClient(settings, vs_http)
        yield


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="videonim-apiservice",
        version="1.0.0",
        docs_url=None,
        redoc_url=None,
        lifespan=_lifespan,
    )

    # CORS — only enabled when CORS_ORIGINS is set
    if settings.cors_origins:
        app.add_middleware(
            CORSMiddleware,
            allow_origins=settings.cors_origins,
            allow_credentials=True,
            allow_methods=["*"],
            allow_headers=["*"],
        )

    app.include_router(auth_router)
    app.include_router(links_router)

    @app.get("/api/healthz", include_in_schema=False)
    async def healthz() -> dict:
        return {"status": "ok"}

    return app
