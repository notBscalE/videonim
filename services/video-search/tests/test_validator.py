"""Unit tests for video_search.validator."""

import pytest

from video_search.validator import normalize_tags, parse_x_url


# ── parse_x_url ────────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    "url, expected_author, expected_tweet_id",
    [
        ("https://x.com/jack/status/20", "jack", "20"),
        ("https://twitter.com/jack/status/20", "jack", "20"),
        ("https://www.x.com/Jack/status/123", "jack", "123"),
        ("https://x.com/user/status/123/video/1", "user", "123"),
        ("https://x.com/user/status/123/video/2", "user", "123"),
        ("https://x.com/user/status/123?s=20", "user", "123"),
        ("https://x.com/user/status/123/video/1?s=20", "user", "123"),
    ],
)
def test_parse_x_url_valid(url, expected_author, expected_tweet_id):
    result = parse_x_url(url)
    assert result is not None
    assert result.author == expected_author
    assert result.tweet_id == expected_tweet_id
    assert result.base_url == f"https://x.com/{expected_author}/status/{expected_tweet_id}"


@pytest.mark.parametrize(
    "url",
    [
        None,
        "",
        "https://x.com/user",
        "https://x.com/user/status/",
        "https://example.com/user/status/123",
        "https://x.com/toolongusername1234/status/123",
        "ftp://x.com/user/status/123",
    ],
)
def test_parse_x_url_invalid(url):
    assert parse_x_url(url) is None


# ── normalize_tags ─────────────────────────────────────────────────────────────


def test_normalize_tags_basic():
    assert normalize_tags(["  Foo  ", "bar", "FOO"]) == ["foo", "bar"]


def test_normalize_tags_collapse_whitespace():
    assert normalize_tags(["hello  world"]) == ["hello world"]


def test_normalize_tags_unicode():
    assert normalize_tags(["שלום", "日本語"]) == ["שלום", "日本語"]


def test_normalize_tags_allowed_punctuation():
    assert normalize_tags(["tag-one", "tag_two"]) == ["tag-one", "tag_two"]


def test_normalize_tags_too_long():
    with pytest.raises(ValueError, match="30 characters"):
        normalize_tags(["a" * 31])


def test_normalize_tags_invalid_char():
    with pytest.raises(ValueError, match="letters, numbers"):
        normalize_tags(["bad!tag"])


def test_normalize_tags_empty_strings_ignored():
    assert normalize_tags(["", "   ", "ok"]) == ["ok"]


def test_normalize_tags_dedup_preserves_order():
    assert normalize_tags(["c", "a", "b", "a"]) == ["c", "a", "b"]
