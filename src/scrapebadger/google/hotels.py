"""Google Hotels client."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any, Literal

if TYPE_CHECKING:
    from scrapebadger._internal.client import BaseClient

HotelsSortBy = Literal["relevance", "price_low", "rating_high", "most_reviewed"]


class HotelsClient:
    """Client for Google Hotels endpoints.

    Example:
        ```python
        hotels = await client.google.hotels.search(
            "Paris",
            check_in="2026-05-01",
            check_out="2026-05-05",
            adults=2,
        )
        ```
    """

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    async def search(
        self,
        q: str,
        *,
        check_in: str,
        check_out: str,
        adults: int = 2,
        currency: str = "USD",
        gl: str = "us",
        hl: str = "en",
        children: int = 0,
        sort_by: HotelsSortBy | None = None,
        min_price: int | None = None,
        max_price: int | None = None,
        hotel_class: str | None = None,
    ) -> dict[str, Any]:
        """Search hotels by location + dates.

        Args:
            q: Location or hotel name.
            check_in: YYYY-MM-DD check-in date.
            check_out: YYYY-MM-DD check-out date.
            adults: Number of adults (1-10, default 2).
            currency: ISO 4217 code the rates are given in (default "USD").
            gl: Country code.
            hl: Language code.
            children: Number of children (0-10, default 0).
            sort_by: "relevance" (Google's default), "price_low", "rating_high"
                or "most_reviewed".
            min_price: Lowest nightly rate to keep, in whole units of ``currency``.
            max_price: Highest nightly rate to keep, in whole units of ``currency``.
            hotel_class: Star classes to keep, 2 to 5: one (``"4"``) or a
                comma-separated list (``"4,5"``).
        """
        params: dict[str, Any] = {
            "q": q,
            "check_in": check_in,
            "check_out": check_out,
            "adults": adults,
            "currency": currency,
            "gl": gl,
            "hl": hl,
            "children": children,
            "sort_by": sort_by,
            "min_price": min_price,
            "max_price": max_price,
            "hotel_class": hotel_class,
        }
        return await self._client.get("/v1/google/hotels/search", params=params)

    async def details(
        self,
        property_token: str,
        *,
        check_in: str,
        check_out: str,
        adults: int = 2,
        currency: str = "USD",
        gl: str = "us",
        hl: str = "en",
    ) -> dict[str, Any]:
        """Get detailed property information.

        Args:
            property_token: Property token from a search response.
            check_in: YYYY-MM-DD.
            check_out: YYYY-MM-DD.
            adults: Number of adults (1-10, default 2).
            currency: ISO 4217 code the rates are given in (default "USD").
            gl: Country code.
            hl: Language code.
        """
        params: dict[str, Any] = {
            "property_token": property_token,
            "check_in": check_in,
            "check_out": check_out,
            "adults": adults,
            "currency": currency,
            "gl": gl,
            "hl": hl,
        }
        return await self._client.get("/v1/google/hotels/details", params=params)
