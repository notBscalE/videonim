"""
fxTwitter-based video resolution.

Uses the public fxTwitter API (api.fxtwitter.com) to find the canonical
embeddable /video/1 URL for a tweet. This handles quote-tweet chains — when
a tweet quotes another tweet that contains the video, the API returns the
quoted tweet's data including its URL, which we use instead.

No authentication required. Single async HTTP call via the shared httpx client.
"""

import logging

import httpx

from video_search.validator import ParsedUrl

logger = logging.getLogger(__name__)

_FXTWITTER_API = "https://api.fxtwitter.com"


async def resolve_embed_url(
    parsed: ParsedUrl, http: httpx.AsyncClient, timeout: int = 30
) -> str:
    """
    Resolve the canonical embeddable /video/1 URL for a tweet.

    Resolution strategy:
      1. Call api.fxtwitter.com/{author}/status/{tweet_id}.
      2. If the tweet has videos directly, use tweet.url + '/video/1'.
      3. If it is a quote tweet and the quoted tweet has videos, use quote.url + '/video/1'.
      4. Fall back to parsed.base_url + '/video/1'.

    Returns the best embeddable URL string.
    """
    api_url = f"{_FXTWITTER_API}/{parsed.author}/status/{parsed.tweet_id}"
    try:
        resp = await http.get(api_url, timeout=timeout)
        resp.raise_for_status()
        data = resp.json()
    except Exception as exc:
        logger.warning("fxTwitter API failed for %s: %s", parsed.base_url, exc)
        return parsed.base_url + "/video/1"

    tweet = data.get("tweet") or {}

    # ── Direct video on this tweet ─────────────────────────────────────────────
    media = tweet.get("media") or {}
    if media.get("videos"):
        return _with_video_suffix(tweet.get("url", parsed.base_url))

    # ── Quote tweet — check the quoted tweet ───────────────────────────────────
    quote = tweet.get("quote") or {}
    if quote:
        quote_media = quote.get("media") or {}
        if quote_media.get("videos"):
            quote_url = quote.get("url", "")
            if quote_url:
                return _with_video_suffix(quote_url)

    # ── Safe fallback ──────────────────────────────────────────────────────────
    return parsed.base_url + "/video/1"


def _with_video_suffix(tweet_url: str) -> str:
    """Append /video/1 unless the URL already has a /video/N path segment."""
    if "/video/" not in tweet_url:
        return tweet_url.rstrip("/") + "/video/1"
    return tweet_url
