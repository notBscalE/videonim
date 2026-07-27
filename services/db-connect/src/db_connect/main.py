"""
db-connect — internal database service.

All routes require X-Service-Token. Only apiservice and auth should call this.
"""

import asyncio
import logging
from contextlib import asynccontextmanager

import aiomysql
from fastapi import FastAPI
from fastapi.responses import JSONResponse

from db_connect.config import get_settings
from db_connect.db import create_pool, ensure_schema
from db_connect.routes.links import router as links_router
from db_connect.routes.users import router as users_router

logger = logging.getLogger(__name__)


async def _connect_with_retry(settings) -> aiomysql.Pool:
    last_error: Exception | None = None
    for attempt in range(1, 21):
        try:
            pool = await create_pool(settings)
            await ensure_schema(pool)
            return pool
        except Exception as exc:
            last_error = exc
            logger.warning("DB not ready (attempt %d/20): %s", attempt, exc)
            await asyncio.sleep(3)
    raise RuntimeError(f"Could not connect to MySQL: {last_error}") from last_error


def create_app() -> FastAPI:
    settings = get_settings()
    logging.basicConfig(level=getattr(logging, settings.log_level, logging.INFO))

    @asynccontextmanager
    async def lifespan(app: FastAPI):
        app.state.settings = settings
        pool = await _connect_with_retry(settings)
        app.state.pool = pool
        logger.info("db-connect ready")
        try:
            yield
        finally:
            pool.close()
            await pool.wait_closed()

    app = FastAPI(title="db-connect", lifespan=lifespan)

    @app.exception_handler(Exception)
    async def _unhandled(request, exc):
        logger.exception("Unhandled exception")
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})

    @app.get("/health")
    async def health():
        return {"status": "ok", "service": "db-connect"}

    app.include_router(users_router, prefix="/users")
    app.include_router(links_router, prefix="/links")

    return app
