"""The source param on the TikTok hashtag/sound video lists reaches the wire."""

from __future__ import annotations

import httpx
import respx

from scrapebadger import ScrapeBadger

BASE = "https://api.test.scrapebadger.com"

_EMPTY = {"region": "US", "videos": [], "pagination": {"cursor": None, "has_more": False}}


@respx.mock
async def test_hashtag_videos_forwards_source_web(client: ScrapeBadger) -> None:
    route = respx.get(f"{BASE}/v1/tiktok/hashtags/capcut/videos").mock(
        return_value=httpx.Response(200, json=_EMPTY)
    )
    await client.tiktok.hashtags.get_videos("capcut", source="web")
    assert route.calls.last.request.url.params["source"] == "web"


@respx.mock
async def test_music_videos_forwards_source_web(client: ScrapeBadger) -> None:
    route = respx.get(f"{BASE}/v1/tiktok/music/123/videos").mock(
        return_value=httpx.Response(200, json=_EMPTY)
    )
    await client.tiktok.music.get_videos("123", source="web")
    assert route.calls.last.request.url.params["source"] == "web"


@respx.mock
async def test_hashtag_videos_defaults_to_auto(client: ScrapeBadger) -> None:
    route = respx.get(f"{BASE}/v1/tiktok/hashtags/capcut/videos").mock(
        return_value=httpx.Response(200, json=_EMPTY)
    )
    await client.tiktok.hashtags.get_videos("capcut")
    assert route.calls.last.request.url.params["source"] == "auto"
