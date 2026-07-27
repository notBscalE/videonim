"""
Links routes exposed to the frontend.

GET    /api/links          — list links (optional ?q= search)
POST   /api/links          — add a new X/Twitter link
PATCH  /api/links/{id}     — update tags on a link
DELETE /api/links/{id}     — delete a link
"""

from fastapi import APIRouter, Depends, Request, status
from pydantic import BaseModel

from apiservice.security import require_auth

router = APIRouter(prefix="/api/links")


class LinkCreateRequest(BaseModel):
    url: str
    tags: list[str] = []


class LinkUpdateRequest(BaseModel):
    tags: list[str]


@router.get("")
async def list_links(
    request: Request,
    q: str | None = None,
    user_id: int = Depends(require_auth),
) -> list[dict]:
    db = request.app.state.db
    return await db.list_links(user_id=user_id, q=q)


@router.post("", status_code=status.HTTP_201_CREATED)
async def create_link(
    body: LinkCreateRequest,
    request: Request,
    user_id: int = Depends(require_auth),
) -> dict:
    vs = request.app.state.video_search
    db = request.app.state.db

    # Validate + resolve URL via video-search
    resolved = await vs.resolve(body.url)

    # Validate + normalize tags via video-search
    normalized_tags = await vs.validate_tags(body.tags)

    return await db.create_link(
        user_id=user_id,
        url=resolved["url"],
        author=resolved["author"],
        tweet_id=resolved["tweet_id"],
        embed_url=resolved["embed_url"],
        tags=normalized_tags,
    )


@router.patch("/{link_id}")
async def update_link(
    link_id: int,
    body: LinkUpdateRequest,
    request: Request,
    user_id: int = Depends(require_auth),
) -> dict:
    vs = request.app.state.video_search
    db = request.app.state.db

    # Validate + normalize tags before persisting
    normalized_tags = await vs.validate_tags(body.tags)
    return await db.update_link(link_id=link_id, user_id=user_id, tags=normalized_tags)


@router.delete("/{link_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_link(
    link_id: int,
    request: Request,
    user_id: int = Depends(require_auth),
) -> None:
    db = request.app.state.db
    await db.delete_link(link_id=link_id, user_id=user_id)
