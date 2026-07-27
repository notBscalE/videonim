"""
Routes for video resolution and tag validation.
"""

from fastapi import APIRouter, Depends, HTTPException, Request, status
from pydantic import BaseModel

from video_search.config import get_settings
from video_search.middleware import require_service_token
from video_search.resolver import resolve_embed_url
from video_search.validator import ParsedUrl, normalize_tags, parse_x_url

router = APIRouter(dependencies=[Depends(require_service_token)])


# ── Request / response models ──────────────────────────────────────────────────


class ResolveRequest(BaseModel):
    url: str


class ResolveResponse(BaseModel):
    url: str
    author: str
    tweet_id: str
    embed_url: str


class ValidateTagsRequest(BaseModel):
    tags: list[str]


class ValidateTagsResponse(BaseModel):
    tags: list[str]


# ── Endpoints ──────────────────────────────────────────────────────────────────


@router.post("/resolve", response_model=ResolveResponse)
async def resolve(request: Request, body: ResolveRequest) -> ResolveResponse:
    """
    Validate an X/Twitter URL and return its embeddable /video/1 URL.

    Calls the fxTwitter API to follow quote-tweet chains and find the video tweet.
    Falls back to constructing the URL from the parsed tweet ID if the API fails.
    """
    parsed: ParsedUrl | None = parse_x_url(body.url)
    if parsed is None:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="Invalid X/Twitter URL — must be https://x.com/{user}/status/{id}",
        )

    settings = get_settings()
    embed_url = await resolve_embed_url(
        parsed, http=request.app.state.http, timeout=settings.resolve_timeout
    )

    return ResolveResponse(
        url=parsed.base_url,
        author=parsed.author,
        tweet_id=parsed.tweet_id,
        embed_url=embed_url,
    )


@router.post("/validate-tags", response_model=ValidateTagsResponse)
def validate_tags(body: ValidateTagsRequest) -> ValidateTagsResponse:
    """
    Normalize and validate a list of tags.

    Returns normalized tags (trimmed, lowercased, de-duplicated) or 422 on
    invalid input (too many, too long, disallowed characters).
    """
    if len(body.tags) > 20:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail="too many tags — maximum 20",
        )
    try:
        normalized = normalize_tags(body.tags)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            detail=str(exc),
        ) from exc
    return ValidateTagsResponse(tags=normalized)
