"""Link CRUD — internal service endpoints. All queries are parameterized."""

import json

import aiomysql
from fastapi import APIRouter, Depends, HTTPException, Query, Request
from fastapi.responses import Response
from pydantic import BaseModel

from db_connect.middleware import require_service_token

router = APIRouter(dependencies=[Depends(require_service_token)])

_SELECT = "id, url, embed_url, author, tweet_id, tags, created_at"


# ── Request schemas ───────────────────────────────────────────────────────────────
class CreateLinkBody(BaseModel):
    user_id: int
    url: str
    embed_url: str
    author: str
    tweet_id: str
    tags: list[str]


class UpdateLinkBody(BaseModel):
    user_id: int   # for ownership check
    tags: list[str]


# ── Helpers ───────────────────────────────────────────────────────────────────────
def _serialize(row: dict) -> dict:
    tags = row["tags"]
    if isinstance(tags, str):
        tags = json.loads(tags)
    return {
        "id": row["id"],
        "url": row["url"],
        "embed_url": row["embed_url"],
        "author": row["author"],
        "tweet_id": row["tweet_id"],
        "tags": tags or [],
        "created_at": row["created_at"],
    }


def _is_dup_entry(exc: Exception) -> bool:
    return isinstance(exc, aiomysql.IntegrityError) and exc.args[0] == 1062


# ── List / search ─────────────────────────────────────────────────────────────────
@router.get("")
async def list_links(
    request: Request,
    user_id: int = Query(...),
    q: str = Query(default=""),
):
    pool: aiomysql.Pool = request.app.state.pool
    search_term = q.strip().lower()

    sql = f"SELECT {_SELECT} FROM links WHERE user_id = %s"
    params: list = [user_id]
    if search_term:
        # Parameterized: no injection possible. Matches author OR any JSON tag element.
        like = f"%{search_term}%"
        sql += " AND (author LIKE %s OR JSON_SEARCH(tags, %s, %s) IS NOT NULL)"
        params.extend([like, "one", like])
    sql += " ORDER BY created_at DESC, id DESC"

    async with pool.acquire() as conn:
        async with conn.cursor(aiomysql.DictCursor) as cur:
            await cur.execute(sql, params)
            rows = await cur.fetchall()
    return [_serialize(r) for r in rows]


# ── Create ────────────────────────────────────────────────────────────────────────
@router.post("", status_code=201)
async def create_link(body: CreateLinkBody, request: Request):
    pool: aiomysql.Pool = request.app.state.pool
    async with pool.acquire() as conn:
        async with conn.cursor(aiomysql.DictCursor) as cur:
            await cur.execute(
                "SELECT id FROM links WHERE user_id = %s AND tweet_id = %s",
                (body.user_id, body.tweet_id),
            )
            if await cur.fetchone():
                raise HTTPException(status_code=409, detail="This video is already on your board")
            try:
                await cur.execute(
                    "INSERT INTO links (user_id, url, embed_url, author, tweet_id, tags)"
                    " VALUES (%s, %s, %s, %s, %s, %s)",
                    (body.user_id, body.url, body.embed_url, body.author, body.tweet_id, json.dumps(body.tags)),
                )
                new_id = cur.lastrowid
                await cur.execute(f"SELECT {_SELECT} FROM links WHERE id = %s", (new_id,))
                return _serialize(await cur.fetchone())
            except Exception as exc:
                if _is_dup_entry(exc):
                    raise HTTPException(status_code=409, detail="This video is already on your board")
                raise


# ── Update tags ───────────────────────────────────────────────────────────────────
@router.patch("/{link_id}")
async def update_link(link_id: int, body: UpdateLinkBody, request: Request):
    pool: aiomysql.Pool = request.app.state.pool
    async with pool.acquire() as conn:
        async with conn.cursor(aiomysql.DictCursor) as cur:
            await cur.execute(
                "SELECT id FROM links WHERE id = %s AND user_id = %s",
                (link_id, body.user_id),
            )
            if not await cur.fetchone():
                raise HTTPException(status_code=404, detail="Link not found")
            await cur.execute(
                "UPDATE links SET tags = %s WHERE id = %s AND user_id = %s",
                (json.dumps(body.tags), link_id, body.user_id),
            )
            await cur.execute(f"SELECT {_SELECT} FROM links WHERE id = %s", (link_id,))
            return _serialize(await cur.fetchone())


# ── Delete ────────────────────────────────────────────────────────────────────────
@router.delete("/{link_id}", status_code=204)
async def delete_link(
    link_id: int,
    request: Request,
    user_id: int = Query(...),
):
    pool: aiomysql.Pool = request.app.state.pool
    async with pool.acquire() as conn:
        async with conn.cursor() as cur:
            await cur.execute(
                "DELETE FROM links WHERE id = %s AND user_id = %s", (link_id, user_id)
            )
            if cur.rowcount == 0:
                raise HTTPException(status_code=404, detail="Link not found")
    return Response(status_code=204)
