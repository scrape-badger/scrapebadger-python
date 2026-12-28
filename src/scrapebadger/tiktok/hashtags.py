"""TikTok Hashtags API client.

Provides methods for hashtag/challenge detail and the videos tagged with a
hashtag.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from scrapebadger.tiktok.models import (
    HashtagNewVideosResponse,
    HashtagResponse,
    VideoListResponse,
)

if TYPE_CHECKING:
    from scrapebadger._internal.client import BaseClient


class HashtagsClient:
    """Client for TikTok hashtag endpoints (detail, videos, new videos).

    Example:
        ```python
        async with ScrapeBadger(api_key="key") as client:
            tag = await client.tiktok.hashtags.get_detail("fyp")
            print(tag.hashtag.view_count)

            videos = await client.tiktok.hashtags.get_videos("fyp")
            for v in videos.videos:
                print(v.description)
        ```
    """

    def __init__(self, client: BaseClient) -> None:
        """Initialize hashtags client.

        Args:
            client: The base HTTP client.
        """
        self._client = client

    async def get_detail(
        self,
        name: str,
        *,
        region: str = "US",
    ) -> HashtagResponse:
        """Get TikTok hashtag/challenge detail.

        Args:
            name: The hashtag name (without the leading '#').
            region: Content region. Defaults to "US".

        Returns:
            Hashtag response with the hashtag detail and the resolved region.

        Raises:
            NotFoundError: If the hashtag doesn't exist.
            AuthenticationError: If the API key is invalid.
        """
        params: dict[str, Any] = {"region": region}
        response = await self._client.get(f"/v1/tiktok/hashtags/{name}", params=params)
        return HashtagResponse.model_validate(response)

    async def get_videos(
        self,
        name: str,
        *,
        region: str = "US",
        count: int = 30,
        cursor: str | None = None,
        source: str = "auto",
    ) -> VideoListResponse:
        """Get videos tagged with a TikTok hashtag.

        Args:
            name: The hashtag name (without the leading '#').
            region: Content region. Defaults to "US".
            count: Number of videos to return (1-50). Defaults to 30.
            cursor: Pagination cursor from a prior response's pagination.cursor;
                omit for the first page.
            source: Video source. "auto" (default) reads the guest app feed
                (cookie-free downloadable media, newest videos only, no web
                ``anchors`` or ``text_language``). "web" reads the web feed:
                it carries ``anchors`` (e.g. the CapCut "Try this template"
                anchor) and ``text_language`` and a broader ranked page, but
                its media URLs are withheld. Set it on the first page.

        Returns:
            Video list response with videos and pagination metadata.
        """
        params: dict[str, Any] = {
            "region": region,
            "count": count,
            "cursor": cursor,
            "source": source,
        }
        response = await self._client.get(f"/v1/tiktok/hashtags/{name}/videos", params=params)
        return VideoListResponse.model_validate(response)

    async def get_new_videos(
        self,
        name: str,
        *,
        region: str = "US",
        within_hours: int = 48,
        cursor: str | None = None,
    ) -> HashtagNewVideosResponse:
        """Poll a TikTok hashtag for videos that earlier polls did not return.

        TikTok has no list of a hashtag by date: this reads its newest videos
        and returns the ones that are new to you, not every new video.

        Args:
            name: The hashtag name (without the leading '#').
            region: Content region. Defaults to "US".
            within_hours: First poll only: how far back a video counts as new
                (1-720). Defaults to 48.
            cursor: ``next_cursor`` of the previous poll; omit on the first.

        Returns:
            The new videos (possibly none) and the cursor for the next poll.

        Example:
            ```python
            cursor = None
            while True:
                poll = await client.tiktok.hashtags.get_new_videos("cooking", cursor=cursor)
                for video in poll.videos:
                    print(video.url)
                cursor = poll.next_cursor
                await asyncio.sleep(3600)
            ```
        """
        params: dict[str, Any] = {
            "region": region,
            "within_hours": within_hours,
            "cursor": cursor,
        }
        response = await self._client.get(f"/v1/tiktok/hashtags/{name}/videos/new", params=params)
        return HashtagNewVideosResponse.model_validate(response)
