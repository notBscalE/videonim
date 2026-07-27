"""
auth service entry point.

Exposes:
  POST /register  — create a new user account
  POST /login     — authenticate and receive a JWT
  GET  /health    — liveness probe (no auth required)
"""

import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator

import httpx
from fastapi import FastAPI

from auth_service.client import DbConnectClient
from auth_service.config import get_settings
from auth_service.routes.auth import router as auth_router
from auth_service.security import get_auth_provider


@asynccontextmanager
async def _lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    logging.basicConfig(level=settings.log_level)

    app.state.settings = settings
    app.state.auth_provider = get_auth_provider(settings)

    async with httpx.AsyncClient(timeout=10.0) as http:
        app.state.db = DbConnectClient(settings, http)
        yield


def create_app() -> FastAPI:
    app = FastAPI(
        title="videonim-auth",
        version="1.0.0",
        docs_url=None,
        redoc_url=None,
        lifespan=_lifespan,
    )

    app.include_router(auth_router)

    @app.get("/health", include_in_schema=False)
    async def health() -> dict:
        return {"status": "ok"}

    return app
