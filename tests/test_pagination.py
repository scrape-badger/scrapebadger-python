"""Tests for cursor pagination."""

from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock, patch

import pytest

from scrapebadger._internal.client import BaseClient
from scrapebadger._internal.config import ClientConfig
from scrapebadger._internal.pagination import paginate


@pytest.fixture
def config() -> ClientConfig:
    return ClientConfig(api_key="test_key", max_retries=1)


@pytest.fixture
def base_client(config: ClientConfig) -> BaseClient:
    return BaseClient(config)


def _make_page(items: list[dict[str, Any]], next_cursor: str | None = None) -> dict[str, Any]:
    data: dict[str, Any] = {"data": items}
    if next_cursor:
        data["next_cursor"] = next_cursor
    return data


class TestPaginateBasic:
    """Tests for basic pagination behaviour (no throttling)."""

    async def test_single_page_no_cursor(self, base_client: BaseClient) -> None:
        """Yields all items from a single page when there is no next_cursor."""
        page = _make_page([{"id": "1"}, {"id": "2"}])
        base_client.get = AsyncMock(return_value=page)  # type: ignore[method-assign]

        results = [item async for item in paginate(base_client, "/v1/test", {}, lambda x: x)]

        assert results == [{"id": "1"}, {"id": "2"}]
        assert base_client.get.call_count == 1

    async def test_multiple_pages_follow_cursor(self, base_client: BaseClient) -> None:
        """Follows next_cursor across multiple pages."""
        page1 = _make_page([{"id": "1"}], next_cursor="cur1")
        page2 = _make_page([{"id": "2"}], next_cursor="cur2")
        page3 = _make_page([{"id": "3"}])

        base_client.get = AsyncMock(  # type: ignore[method-assign]
            side_effect=[page1, page2, page3]
        )

        results = [item async for item in paginate(base_client, "/v1/test", {}, lambda x: x)]

        assert results == [{"id": "1"}, {"id": "2"}, {"id": "3"}]
        # second call must include cursor=cur1
        _, kwargs = base_client.get.call_args_list[1]
        assert kwargs["params"]["cursor"] == "cur1"

    async def test_max_pages_limits_fetching(self, base_client: BaseClient) -> None:
        """Stops after max_pages regardless of next_cursor."""
        page = _make_page([{"id": "1"}], next_cursor="cur")
        base_client.get = AsyncMock(return_value=page)  # type: ignore[method-assign]

        results = [
            item async for item in paginate(base_client, "/v1/test", {}, lambda x: x, max_pages=2)
        ]

        assert len(results) == 2
        assert base_client.get.call_count == 2

    async def test_max_items_limits_yielding(self, base_client: BaseClient) -> None:
        """Stops yielding once max_items is reached."""
        page1 = _make_page([{"id": "1"}, {"id": "2"}, {"id": "3"}], next_cursor="c")
        page2 = _make_page([{"id": "4"}])
        base_client.get = AsyncMock(  # type: ignore[method-assign]
            side_effect=[page1, page2]
        )

        results = [
            item async for item in paginate(base_client, "/v1/test", {}, lambda x: x, max_items=2)
        ]

        assert len(results) == 2
        assert results == [{"id": "1"}, {"id": "2"}]

    async def test_empty_data_field_stops_iteration(self, base_client: BaseClient) -> None:
        """Treats empty data list as last page."""
        page = _make_page([], next_cursor="ghost")
        base_client.get = AsyncMock(return_value=page)  # type: ignore[method-assign]

        results = [item async for item in paginate(base_client, "/v1/test", {}, lambda x: x)]

        assert results == []

    async def test_echoed_cursor_stops_iteration(self, base_client: BaseClient) -> None:
        """Stops when the backend echoes the same cursor it was given (SCR-52).

        A non-advancing cursor would otherwise re-fetch the page just yielded,
        causing the 'repeats first page' loop. Only two pages are mocked, so a
        third call would raise StopIteration and fail this test.
        """
        page1 = _make_page([{"id": "1"}], next_cursor="c")
        page2 = _make_page([{"id": "2"}], next_cursor="c")  # echoes "c"
        base_client.get = AsyncMock(  # type: ignore[method-assign]
            side_effect=[page1, page2]
        )

        results = [item async for item in paginate(base_client, "/v1/test", {}, lambda x: x)]

        assert results == [{"id": "1"}, {"id": "2"}]
        assert base_client.get.call_count == 2

    async def test_item_parser_is_applied(self, base_client: BaseClient) -> None:
        """Applies item_parser to each raw dict."""
        page = _make_page([{"value": 1}, {"value": 2}])
        base_client.get = AsyncMock(return_value=page)  # type: ignore[method-assign]

        results = [
            item async for item in paginate(base_client, "/v1/test", {}, lambda x: x["value"] * 10)
        ]

        assert results == [10, 20]


class TestPaginateNoThrottling:
    """Pagination no longer slows down: the API has no per-minute limit (SCR-736)."""

    async def test_never_sleeps_between_pages(self, base_client: BaseClient) -> None:
        """Fetches the next page right away."""
        page1 = _make_page([{"id": "1"}], next_cursor="c1")
        page2 = _make_page([{"id": "2"}], next_cursor="c2")
        page3 = _make_page([{"id": "3"}])
        base_client.get = AsyncMock(side_effect=[page1, page2, page3])  # type: ignore[method-assign]

        with patch("asyncio.sleep") as mock_sleep:
            results = [item async for item in paginate(base_client, "/v1/test", {}, lambda x: x)]

        assert results == [{"id": "1"}, {"id": "2"}, {"id": "3"}]
        mock_sleep.assert_not_called()

    def test_throttle_helpers_are_gone(self) -> None:
        """The X-RateLimit header parsing was removed with the headers."""
        from scrapebadger._internal import pagination

        for name in (
            "_RATE_LIMIT_THRESHOLD",
            "_compute_throttle_delay",
            "_extract_throttle_delay",
            "_maybe_throttle_between_pages",
        ):
            assert not hasattr(pagination, name)
