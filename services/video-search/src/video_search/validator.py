"""
URL validation and tag normalization.

This module absorbs all domain-validation logic from the old videonim-x-url and
videonim-contracts packages. It is the single authoritative place for:
  - Parsing and validating X / Twitter tweet URLs
  - Normalizing and validating tags
"""

import re
import unicodedata
from dataclasses import dataclass

# ── X/Twitter URL ─────────────────────────────────────────────────────────────────
# Accepts:
#   https://x.com/avisol2025/status/2061750925677539401/video/1
#   https://twitter.com/jack/status/20
#   https://www.x.com/user/status/123456?s=20
_X_URL_RE = re.compile(
    r"^https?://(?:www\.)?(?:x|twitter)\.com/([A-Za-z0-9_]{1,15})"
    r"/status/(\d{1,25})(?:/video/\d+)?/?(?:\?\S*)?$"
)


@dataclass(frozen=True)
class ParsedUrl:
    author: str       # lowercased handle
    tweet_id: str
    # Normalized URL: always includes /video/1
    base_url: str     # https://x.com/{author}/status/{tweet_id}


def parse_x_url(url: str | None) -> ParsedUrl | None:
    """
    Validate and parse an X/Twitter status URL.
    Returns None if the URL does not match.
    """
    match = _X_URL_RE.match((url or "").strip())
    if not match:
        return None
    author = match.group(1).lower()
    tweet_id = match.group(2)
    base_url = f"https://x.com/{author}/status/{tweet_id}"
    return ParsedUrl(author=author, tweet_id=tweet_id, base_url=base_url)


# ── Tag validation ────────────────────────────────────────────────────────────────
MAX_TAGS = 20
MAX_TAG_LEN = 30


def _valid_tag_char(char: str) -> bool:
    """Allow Unicode letters, numbers, combining marks, space, '_', and '-'."""
    if char in (" ", "_", "-"):
        return True
    cat = unicodedata.category(char)
    return cat.startswith(("L", "N", "M"))


def normalize_tags(raw_tags: list[str]) -> list[str]:
    """Strip, collapse whitespace, lowercase, validate chars, de-duplicate."""
    result: list[str] = []
    seen: set[str] = set()
    for raw in raw_tags:
        tag = " ".join(raw.split()).lower()
        if not tag:
            continue
        if len(tag) > MAX_TAG_LEN:
            raise ValueError(f"each tag must be at most {MAX_TAG_LEN} characters")
        if not all(_valid_tag_char(c) for c in tag):
            raise ValueError("tags may only contain letters, numbers, spaces, '_' and '-'")
        if tag not in seen:
            seen.add(tag)
            result.append(tag)
    return result
