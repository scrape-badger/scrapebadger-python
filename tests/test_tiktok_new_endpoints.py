"""A video by its link, and polling a hashtag for new videos (SCR-890)."""

from __future__ import annotations

import httpx
import respx

from scrapebadger import ScrapeBadger

BASE = "https://api.test.scrapebadger.com"


@respx.mock
async def test_get_by_url_sends_the_link(client: ScrapeBadger) -> None:
    route = respx.get(f"{BASE}/v1/tiktok/videos/by_url").mock(
        return_value=httpx.Response(200, json={"region": "US", "video": {"id": "1"}})
    )
    result = await client.tiktok.videos.get_by_url("https://vm.tiktok.com/abc/")
    assert route.calls.last.request.url.params["url"] == "https://vm.tiktok.com/abc/"
    assert result.video.id == "1"


@respx.mock
async def test_new_videos_poll_continues_from_the_cursor(client: ScrapeBadger) -> None:
    route = respx.get(f"{BASE}/v1/tiktok/hashtags/cooking/videos/new").mock(
        return_value=httpx.Response(
            200,
            json={
                "videos": [],
                "next_cursor": "hn1_x",
                "scanned": 60,
                "since_utc": 1798300000,
                "since_at": "2026-12-26T00:00:00Z",
                "region": "US",
            },
        )
    )
    first = await client.tiktok.hashtags.get_new_videos("cooking", within_hours=24)
    params = route.calls.last.request.url.params
    assert params["within_hours"] == "24"
    assert "cursor" not in params
    await client.tiktok.hashtags.get_new_videos("cooking", cursor=first.next_cursor)
    assert route.calls.last.request.url.params["cursor"] == "hn1_x"
