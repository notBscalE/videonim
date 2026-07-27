"""
yt-dlp-based video resolution.

Takes a parsed X/Twitter URL and tries to find the canonical embeddable
/video/1 URL. This handles the case where the pasted link is a quote-tweet
or a reply that references the original video tweet — yt-dlp follows the
chain and returns the tweet that contains the actual video.

The yt-dlp call is CPU-bound and blocking; it runs in a thread-pool executor
so it does not block the async event loop.
"""

import asyncio
import logging
import re
from concurrent.futures import ThreadPoolExecutor

from video_search.validator import ParsedUrl

logger = logging.getLogger(__name__)

# Reuse a small thread pool for yt-dlp calls.
_executor = ThreadPoolExecutor(max_workers=4, thread_name_prefix="ytdlp")

# Pattern to extract /video/N suffix from a URL (may be /video/1 or /video/2 etc.)
_VIDEO_SUFFIX_RE = re.compile(r"/video/\d+")


def _ytdlp_extract(url: str, timeout: int) -> dict | None:
    """
    Synchronous yt-dlp extraction — runs in an executor thread.
    Returns the info dict on success, None on failure.
    """
    try:
        from yt_dlp import YoutubeDL  # noqa: PLC0415

        opts = {
            "quiet": True,
            "no_warnings": True,
            "skip_download": True,
            "socket_timeout": timeout,
            # Do not download, just extract metadata.
            "extract_flat": False,
        }
        with YoutubeDL(opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return info
    except Exception as exc:
        logger.warning("yt-dlp extraction failed for %s: %s", url, exc)
        return None


async def resolve_embed_url(parsed: ParsedUrl, timeout: int = 30) -> str:
    """
    Attempt to resolve the canonical embeddable /video/1 URL for a tweet.

    Resolution strategy:
      1. Run yt-dlp in an executor thread (handles quote-tweet chains).
      2. Use the 'webpage_url' field if it points to a /video/N URL.
      3. Fall back to parsed.base_url + '/video/1' if yt-dlp fails or finds no video.

    Returns the best embeddable URL string.
    """
    loop = asyncio.get_event_loop()
    try:
        info = await asyncio.wait_for(
            loop.run_in_executor(_executor, _ytdlp_extract, parsed.base_url, timeout),
            timeout=timeout + 5,  # a little headroom over the socket timeout
        )
    except asyncio.TimeoutError:
        logger.warning("yt-dlp timed out for %s", parsed.base_url)
        info = None

    if info:
        # yt-dlp may resolve a quote-tweet chain; 'webpage_url' is the canonical URL.
        webpage_url: str = info.get("webpage_url", "")
        if webpage_url and _VIDEO_SUFFIX_RE.search(webpage_url):
            return webpage_url
        # If no /video/N suffix but yt-dlp returned a result, append /video/1.
        if webpage_url and "x.com" in webpage_url or "twitter.com" in webpage_url:
            return webpage_url.rstrip("/") + "/video/1"

    # Safe fallback: construct the canonical URL from the originally parsed tweet.
    return parsed.base_url + "/video/1"
