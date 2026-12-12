"""Exercise the generated Trustpilot client through the public SDK and HTTP transport."""

from __future__ import annotations

from typing import Any

import httpx
import respx

from scrapebadger import ScrapeBadger

BASE = "https://api.test.scrapebadger.com"


def _ok(payload: dict[str, Any], credits: str = "10") -> httpx.Response:
    return httpx.Response(200, json=payload, headers={"X-Credits-Used": credits})


@respx.mock
async def test_get_business_uses_the_domain_path(client: ScrapeBadger) -> None:
    payload = {"business": {"domain": "www.amazon.com", "trust_score": 1.7}, "ai_summary": None}
    route = respx.get(f"{BASE}/v1/trustpilot/businesses/www.amazon.com").mock(
        return_value=_ok(payload)
    )

    result = await client.trustpilot.get_business("www.amazon.com")

    assert route.call_count == 1
    assert dict(route.calls.last.request.url.params) == {}
    assert result == payload


@respx.mock
async def test_get_business_reviews_sends_every_filter(client: ScrapeBadger) -> None:
    payload = {"business": {"domain": "www.booking.com"}, "reviews": [], "page": 2}
    route = respx.get(f"{BASE}/v1/trustpilot/businesses/www.booking.com/reviews").mock(
        return_value=_ok(payload)
    )

    result = await client.trustpilot.get_business_reviews(
        "www.booking.com",
        page=2,
        stars="1,2",
        languages="en",
        sort="recency",
        date="last30days",
        verified=True,
        replies=True,
        search="refund",
        topics="delivery_service",
    )

    assert dict(route.calls.last.request.url.params) == {
        "page": "2",
        "stars": "1,2",
        "languages": "en",
        "sort": "recency",
        "date": "last30days",
        "verified": "true",
        "replies": "true",
        "search": "refund",
        "topics": "delivery_service",
    }
    assert result == payload


@respx.mock
async def test_get_business_reviews_defaults_leave_out_unset_filters(
    client: ScrapeBadger,
) -> None:
    route = respx.get(f"{BASE}/v1/trustpilot/businesses/paypal.com/reviews").mock(
        return_value=_ok({"reviews": []}, credits="0")
    )

    await client.trustpilot.get_business_reviews("paypal.com")

    assert dict(route.calls.last.request.url.params) == {
        "page": "1",
        "languages": "all",
        "sort": "recency",
        "verified": "false",
        "replies": "false",
    }


@respx.mock
async def test_get_review_uses_the_review_id_path(client: ScrapeBadger) -> None:
    payload = {"review": {"id": "5a5f110e6116dd0f107886be"}}
    route = respx.get(f"{BASE}/v1/trustpilot/reviews/5a5f110e6116dd0f107886be").mock(
        return_value=_ok(payload)
    )

    result = await client.trustpilot.get_review("5a5f110e6116dd0f107886be")

    assert route.call_count == 1
    assert result == payload


@respx.mock
async def test_search_businesses_sends_query_and_country(client: ScrapeBadger) -> None:
    payload = {"businesses": [{"domain": "monzo.com"}], "page": 1}
    route = respx.get(f"{BASE}/v1/trustpilot/search").mock(return_value=_ok(payload, credits="5"))

    result = await client.trustpilot.search_businesses(query="monzo", country="GB", page_size=5)

    assert dict(route.calls.last.request.url.params) == {
        "query": "monzo",
        "country": "GB",
        "page": "1",
        "page_size": "5",
    }
    assert result == payload


@respx.mock
async def test_categories_list_and_category_rankings(client: ScrapeBadger) -> None:
    tree = {"categories": [{"id": "bank", "name": "Bank"}]}
    ranking = {"category": {"id": "bank"}, "businesses": []}
    list_route = respx.get(f"{BASE}/v1/trustpilot/categories").mock(
        return_value=_ok(tree, credits="2")
    )
    category_route = respx.get(f"{BASE}/v1/trustpilot/categories/bank").mock(
        return_value=_ok(ranking)
    )

    assert await client.trustpilot.list_categories() == tree
    result = await client.trustpilot.get_category_businesses(
        "bank", country="GB", min_stars="4", claimed=True, sort="reviews_count"
    )

    assert list_route.call_count == 1
    assert dict(category_route.calls.last.request.url.params) == {
        "country": "GB",
        "page": "1",
        "sort": "reviews_count",
        "min_stars": "4",
        "claimed": "true",
    }
    assert result == ranking
