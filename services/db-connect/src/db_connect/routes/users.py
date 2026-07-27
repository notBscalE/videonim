"""User CRUD — internal service endpoints."""

import aiomysql
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import BaseModel

from db_connect.middleware import require_service_token

router = APIRouter(dependencies=[Depends(require_service_token)])


# ── Request / response schemas ────────────────────────────────────────────────────
class CreateUserBody(BaseModel):
    username: str
    password_hash: str


# ── Helpers ───────────────────────────────────────────────────────────────────────
def _public_user(row: dict) -> dict:
    return {"id": row["id"], "username": row["username"], "created_at": row["created_at"]}


def _is_dup_entry(exc: Exception) -> bool:
    return isinstance(exc, aiomysql.IntegrityError) and exc.args[0] == 1062


# ── Endpoints ─────────────────────────────────────────────────────────────────────
@router.get("/{user_id}")
async def get_user(user_id: int, request: Request):
    pool: aiomysql.Pool = request.app.state.pool
    async with pool.acquire() as conn:
        async with conn.cursor(aiomysql.DictCursor) as cur:
            await cur.execute(
                "SELECT id, username, created_at FROM users WHERE id = %s", (user_id,)
            )
            row = await cur.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="User not found")
    return _public_user(row)


@router.get("/by-username/{username}")
async def get_user_by_username(username: str, request: Request):
    """Returns the full row including password_hash — for the auth service only."""
    pool: aiomysql.Pool = request.app.state.pool
    async with pool.acquire() as conn:
        async with conn.cursor(aiomysql.DictCursor) as cur:
            await cur.execute(
                "SELECT id, username, password_hash, created_at FROM users WHERE username = %s",
                (username,),
            )
            row = await cur.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="User not found")
    # Return the full row (hash included); caller is responsible for not leaking it further.
    return {
        "id": row["id"],
        "username": row["username"],
        "password_hash": row["password_hash"],
        "created_at": row["created_at"],
    }


@router.post("", status_code=201)
async def create_user(body: CreateUserBody, request: Request):
    pool: aiomysql.Pool = request.app.state.pool
    async with pool.acquire() as conn:
        async with conn.cursor(aiomysql.DictCursor) as cur:
            # Fast-path duplicate check before insert.
            await cur.execute(
                "SELECT id FROM users WHERE username = %s", (body.username,)
            )
            if await cur.fetchone():
                raise HTTPException(status_code=409, detail="Username already taken")
            try:
                await cur.execute(
                    "INSERT INTO users (username, password_hash) VALUES (%s, %s)",
                    (body.username, body.password_hash),
                )
                new_id = cur.lastrowid
                await cur.execute(
                    "SELECT id, username, created_at FROM users WHERE id = %s", (new_id,)
                )
                row = await cur.fetchone()
                return _public_user(row)
            except Exception as exc:
                # Guard against race condition between check and insert.
                if _is_dup_entry(exc):
                    raise HTTPException(status_code=409, detail="Username already taken")
                raise
