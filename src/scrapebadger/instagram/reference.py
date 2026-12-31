"""Instagram hashtag, location, and audio API clients.

These endpoints return standalone entities plus their associated media feeds,
so they live together in one reference module.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from scrapebadger.instagram.models import (
    Audio,
    Hashtag,
    Location,
    Media,
    Paginated,
)

if TYPE_CHECKING:
    from scrapebadger._internal.client import BaseClient


class HashtagsClient:
    """Client for Instagram hashtag endpoints."""

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    async def get(self, tag: str) -> Hashtag:
        """Get a hashtag's info (media count, cover)."""
        response = await self._client.get(f"/v1/instagram/hashtags/{tag}")
        return Hashtag.model_validate(response)

    async def top(
        self, tag: str, *, amount: int = 20, cursor: str | None = None
    ) -> Paginated[Media]:
        """Get the top/popular media for a hashtag."""
        return await _media(self._client, f"/v1/instagram/hashtags/{tag}/top", amount, cursor)

    async def recent(
        self, tag: str, *, amount: int = 20, cursor: str | None = None
    ) -> Paginated[Media]:
        """Get the most recent media for a hashtag."""
        return await _media(self._client, f"/v1/instagram/hashtags/{tag}/recent", amount, cursor)

    async def reels(
        self, tag: str, *, amount: int = 20, cursor: str | None = None
    ) -> Paginated[Media]:
        """Get reels for a hashtag, in one page (``cursor`` has no effect)."""
        return await _media(self._client, f"/v1/instagram/hashtags/{tag}/reels", amount, cursor)


class LocationsClient:
    """Client for Instagram location endpoints."""

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    async def get(self, pk: str) -> Location:
        """Get a location's info."""
        response = await self._client.get(f"/v1/instagram/locations/{pk}")
        return Location.model_validate(response)

    async def top(
        self, pk: str, *, amount: int = 20, cursor: str | None = None
    ) -> Paginated[Media]:
        """Get the top/popular media for a location."""
        return await _media(self._client, f"/v1/instagram/locations/{pk}/top", amount, cursor)

    async def recent(
        self, pk: str, *, amount: int = 20, cursor: str | None = None
    ) -> Paginated[Media]:
        """Get the most recent media for a location."""
        return await _media(self._client, f"/v1/instagram/locations/{pk}/recent", amount, cursor)

    async def search(
        self,
        query: str | None = None,
        *,
        lat: float | None = None,
        lng: float | None = None,
    ) -> Paginated[Location]:
        """Search the places near a point.

        The places have no ``pk``. The one the other location methods take is
        ``location.pk`` of a post.

        Args:
            query: A name. Instagram answers with an empty list for one at present.
            lat: Latitude of the point.
            lng: Longitude of the point.
        """
        params: dict[str, Any] = {"query": query, "lat": lat, "lng": lng}
        response = await self._client.get("/v1/instagram/locations/search", params=params)
        return Paginated[Location].model_validate(response)


class AudioClient:
    """Client for Instagram audio/music endpoints."""

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    async def get(self, audio_id: str) -> Audio:
        """Get an audio track's info."""
        response = await self._client.get(f"/v1/instagram/audio/{audio_id}")
        return Audio.model_validate(response)

    async def media(
        self, audio_id: str, *, amount: int = 20, cursor: str | None = None
    ) -> Paginated[Media]:
        """Get media that use an audio track (``amount`` has no effect)."""
        return await _media(self._client, f"/v1/instagram/audio/{audio_id}/media", amount, cursor)

    async def trending(self, *, product: str = "feed_post") -> Paginated[Audio]:
        """Get currently-trending audio tracks.

        Args:
            product: Where the audio is used: ``"feed_post"``, ``"music_in_feed"``
                or ``"story_camera_clips_v2"``.
        """
        response = await self._client.get(
            "/v1/instagram/audio/trending", params={"product": product}
        )
        return Paginated[Audio].model_validate(response)


async def _media(
    client: BaseClient, path: str, amount: int, cursor: str | None
) -> Paginated[Media]:
    params: dict[str, Any] = {"amount": amount, "cursor": cursor}
    response = await client.get(path, params=params)
    return Paginated[Media].model_validate(response)
