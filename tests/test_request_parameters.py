"""The request each optional parameter puts on the wire."""

from __future__ import annotations

import json
from typing import Any

import httpx
import pytest
import respx

from scrapebadger import ScrapeBadger

BASE = "https://example.test"
MONITOR = {
    "id": "m1",
    "name": "Tech",
    "usernames": ["naval"],
    "status": "active",
    "status_reason": None,
    "webhook_url": None,
    "webhook_secret_set": False,
    "filter_types": ["original", "reply"],
    "credits_per_account_per_day": 30.0,
    "estimated_credits_per_day": 30.0,
    "pricing_tier": "Standard",
    "created_at": "2026-12-29T00:00:00Z",
    "updated_at": "2026-12-29T00:00:00Z",
}
DEPOP = {"products": [], "market": "us", "query": "nike", "username": "shop"}
DEPOP["meta"] = {"result_count": 0, "page": 2, "has_more": True, "next_cursor": "next"}
EBAY_PAGE = {"domain": "com", "query": "shoes", "results": [], "pagination": {}}
HOTEL = {"check_in": "2027-05-01", "check_out": "2027-05-05"}
REVIEWS = {"mode": "public", "max_pages": 2, "per_star": True, "limit": 5}
LEGS = [
    {"departure_id": "JFK", "arrival_id": "LHR", "date": "2027-06-15"},
    {"departure_id": "LHR", "arrival_id": "CDG", "date": "2027-06-18"},
]

# method, arguments, "VERB path", parameters that must be sent, response
CASES: list[tuple[str, tuple[Any, ...], dict[str, Any], str, dict[str, Any], dict[str, Any]]] = [
    (
        "google.search.search",
        ("a",),
        {"require_resolved_links": True},
        "GET /v1/google/search",
        {"require_resolved_links": "true"},
        {},
    ),
    (
        "google.search.light",
        ("a",),
        {"require_resolved_links": True},
        "GET /v1/google/light/search",
        {"require_resolved_links": "true"},
        {},
    ),
    (
        "google.hotels.search",
        ("Paris",),
        {
            **HOTEL,
            "children": 1,
            "hl": "fr",
            "sort_by": "price_low",
            "min_price": 50,
            "max_price": 200,
            "hotel_class": "4,5",
        },
        "GET /v1/google/hotels/search",
        {
            "children": "1",
            "hl": "fr",
            "sort_by": "price_low",
            "min_price": "50",
            "max_price": "200",
            "hotel_class": "4,5",
        },
        {},
    ),
    (
        "google.hotels.details",
        ("tok",),
        {**HOTEL, "adults": 3, "currency": "EUR", "gl": "fr", "hl": "fr"},
        "GET /v1/google/hotels/details",
        {"property_token": "tok", "adults": "3", "currency": "EUR", "gl": "fr", "hl": "fr"},
        {},
    ),
    (
        "google.shopping.offers",
        ("0012345678905",),
        {"domain": "google.co.uk"},
        "GET /v1/google/shopping/offers",
        {"domain": "google.co.uk"},
        {},
    ),
    (
        "google.flights.search",
        ("JFK", "LHR", "2027-06-15"),
        {"return_date": "2027-06-22", "departure_token": "dep"},
        "GET /v1/google/flights/search",
        {"departure_token": "dep"},
        {},
    ),
    (
        "google.flights.booking_options",
        ("sel",),
        {"currency": "EUR", "gl": "de", "hl": "de"},
        "GET /v1/google/flights/booking_options",
        {"selection_token": "sel", "currency": "EUR", "gl": "de", "hl": "de"},
        {},
    ),
    (
        "google.products.detail",
        (),
        {"page_token": "pt"},
        "GET /v1/google/products/detail",
        {"page_token": "pt", "product_id": None, "q": None},
        {},
    ),
    (
        "reddit.posts.trending",
        (),
        {"sort": "top", "time_filter": "week"},
        "GET /v1/reddit/posts/trending",
        {"sort": "top", "t": "week"},
        {"posts": [], "pagination": {}},
    ),
    (
        "instagram.search.users",
        ("cats",),
        {"amount": 50},
        "GET /v1/instagram/search/users",
        {"query": "cats", "amount": "50"},
        {},
    ),
    (
        "instagram.search.reels",
        ("nike",),
        {"cursor": "c"},
        "GET /v1/instagram/search/reels",
        {"query": "nike", "cursor": "c"},
        {},
    ),
    (
        "instagram.locations.search",
        (),
        {"lat": 40.7, "lng": -74.0},
        "GET /v1/instagram/locations/search",
        {"lat": "40.7", "lng": "-74.0"},
        {},
    ),
    (
        "instagram.audio.trending",
        (),
        {"product": "music_in_feed"},
        "GET /v1/instagram/audio/trending",
        {"product": "music_in_feed"},
        {},
    ),
    (
        "google_play.get_app_permissions",
        ("com.a",),
        {"country": "DE"},
        "GET /v1/google-play/apps/com.a/permissions",
        {"country": "DE"},
        {},
    ),
    (
        "instagram.search.top",
        ("nike",),
        {"cursor": "c"},
        "GET /v1/instagram/search/top",
        {"query": "nike", "cursor": "c"},
        {},
    ),
    (
        "twitter.tweets.get_by_id",
        ("123",),
        {"cursor": "c"},
        "GET /v1/twitter/tweets/tweet/123",
        {"cursor": "c"},
        {"id": "123"},
    ),
    (
        "twitter.stream.create_monitor",
        ("Tech", ["naval"], 60.0),
        {"filter_types": ["original", "reply"]},
        "POST /v1/twitter/stream/monitors",
        {"filter_types": ["original", "reply"]},
        MONITOR,
    ),
    (
        "twitter.stream.update_monitor",
        ("m1",),
        {"filter_types": ["quote"]},
        "PATCH /v1/twitter/stream/monitors/m1",
        {"filter_types": ["quote"]},
        MONITOR,
    ),
    (
        "twitter.stream.list_filter_rules",
        (),
        {"page": 3, "page_size": 50},
        "GET /v1/twitter/stream/filter-rules",
        {"page": "3", "page_size": "50"},
        {"rules": [], "total": 0, "page": 3, "page_size": 50},
    ),
    (
        "twitter.stream.list_filter_rules",
        (),
        {"limit": 10, "offset": 20},
        "GET /v1/twitter/stream/filter-rules",
        {"page": "3", "page_size": "10"},
        {"rules": [], "total": 0, "page": 3, "page_size": 10},
    ),
    (
        "amazon.products.offers",
        ("B0",),
        {"page": 2},
        "GET /v1/amazon/products/B0/offers",
        {"page": "2"},
        {"asin": "B0", "domain": "com"},
    ),
    (
        "amazon.products.reviews",
        ("B0",),
        REVIEWS,
        "GET /v1/amazon/products/B0/reviews",
        {"mode": "public", "max_pages": "2", "per_star": "true", "limit": "5"},
        {"asin": "B0", "domain": "com"},
    ),
    (
        "amazon.reference.categories",
        (),
        {"domain": "de"},
        "GET /v1/amazon/categories",
        {"domain": "de"},
        {},
    ),
    (
        "ebay.search.search",
        ("shoes",),
        {"location": "domestic", "language": "english", "postal_code": "10001"},
        "GET /v1/ebay/search",
        {"location": "domestic", "language": "english", "postal_code": "10001"},
        EBAY_PAGE,
    ),
    (
        "ebay.search.completed",
        ("shoes",),
        {"location": "worldwide", "language": "japanese"},
        "GET /v1/ebay/completed",
        {"location": "worldwide", "language": "japanese"},
        EBAY_PAGE,
    ),
    (
        "ebay.items.get_item",
        ("1",),
        {"postal_code": "10001"},
        "GET /v1/ebay/items/1",
        {"postal_code": "10001"},
        {"domain": "com", "item": {"item_id": "1"}},
    ),
    (
        "chatgpt.ask.ask",
        ("what is this?",),
        {"image_base64": "aGk=", "country": "DE", "web_search": "force"},
        "POST /v1/chatgpt/ask",
        {
            "prompt": "what is this?",
            "image_base64": "aGk=",
            "image_url": None,
            "country": "DE",
            "web_search": "force",
        },
        {"prompt": "what is this?", "answer": "A badger."},
    ),
    (
        "naver.products.get",
        ("123",),
        {"include_detail": True},
        "GET /v1/naver/products/123",
        {"include_detail": "true"},
        {},
    ),
    ("depop.search", ("nike",), {"cursor": "c"}, "GET /v1/depop/search", {"cursor": "c"}, DEPOP),
    (
        "depop.get_user_products",
        ("shop",),
        {"cursor": "c"},
        "GET /v1/depop/users/shop/products",
        {"cursor": "c"},
        DEPOP,
    ),
    (
        "immobiliare.get_agency_listings",
        (7,),
        {"contract": "rent"},
        "GET /v1/immobiliare/agencies/7/listings",
        {"contract": "rent"},
        {"agency_id": 7, "listings": [], "count": 0, "page": 1, "market": "it"},
    ),
    (
        "google.search.search",
        ("a",),
        {"output": "html", "pages": 2},
        "GET /v1/google/search",
        {"output": "html", "pages": "2"},
        {"pages": [{"html": "<html>"}, {"html": "<html>"}]},
    ),
    (
        "google.shopping.search",
        ("shoes",),
        {"start": 60},
        "GET /v1/google/shopping/search",
        {"start": "60"},
        {},
    ),
    (
        "google.flights.search",
        ("JFK", "LHR", "2027-06-15"),
        {"trip_type": "multi_city", "legs": LEGS},
        "GET /v1/google/flights/search",
        {"trip_type": "multi_city", "legs": json.dumps(LEGS)},
        {},
    ),
    (
        "youtube.channels.get_shorts",
        ("@mkbhd",),
        {"include_published_at": True},
        "GET /v1/youtube/channels/@mkbhd/shorts",
        {"include_published_at": "true"},
        {},
    ),
    (
        "app_store.get_developer_apps",
        ("1",),
        {"limit": 5},
        "GET /v1/app-store/developers/1",
        {"limit": "5"},
        {},
    ),
    (
        "linkedin.geo_suggest",
        ("London",),
        {"country": "gb"},
        "GET /v1/linkedin/geo/suggest",
        {"country": "gb"},
        {"query": "London", "type": "geo", "results": []},
    ),
    (
        "tiktok.videos.get_comments",
        ("7",),
        {"username": "u"},
        "GET /v1/tiktok/videos/7/comments",
        {"username": "u"},
        {"video_id": "7", "region": "US"},
    ),
    (
        "tiktok.videos.get_related",
        ("7",),
        {"username": "u"},
        "GET /v1/tiktok/videos/7/related",
        {"username": "u"},
        {"region": "US"},
    ),
    (
        "tiktok.videos.get_transcript",
        ("7",),
        {"username": "u"},
        "GET /v1/tiktok/videos/7/transcript",
        {"username": "u"},
        {"video_id": "7", "region": "US"},
    ),
    (
        "tiktok.videos.get_comment_replies",
        ("9",),
        {"video_id": "7", "username": "u"},
        "GET /v1/tiktok/comments/9/replies",
        {"username": "u"},
        {"video_id": "7", "region": "US"},
    ),
]
WEB = {
    "method": "POST",
    "request_body": "a=1",
    "content_type": "application/x-www-form-urlencoded",
    "proxy_tier": "premium",
    "eval_js": "document.title",
}
for name, args in (("web.scrape", ("https://a.test",)), ("web.extract", ("https://a.test", "p"))):
    CASES.append((name, args, WEB, "POST /v1/web/scrape", WEB, {"success": True, "url": "u"}))


async def _call(
    name: str, args: tuple[Any, ...], kwargs: dict[str, Any], endpoint: str, answer: dict[str, Any]
) -> tuple[Any, dict[str, Any]]:
    """Call ``name`` on a client and return its result and the parameters it sent."""
    verb, path = endpoint.split(" ")
    with respx.mock:
        route = respx.request(verb, BASE + path).mock(return_value=httpx.Response(200, json=answer))
        async with ScrapeBadger(api_key="test", base_url=BASE) as client:
            method: Any = client
            for part in name.split("."):
                method = getattr(method, part)
            result = await method(*args, **kwargs)
        request = route.calls.last.request
    return result, json.loads(request.content) if verb != "GET" else dict(request.url.params)


@pytest.mark.parametrize(
    ("name", "args", "kwargs", "endpoint", "expected", "answer"),
    CASES,
    ids=[f"{case[0]}({','.join(case[2])})" for case in CASES],
)
async def test_parameters_reach_the_request(
    name: str,
    args: tuple[Any, ...],
    kwargs: dict[str, Any],
    endpoint: str,
    expected: dict[str, Any],
    answer: dict[str, Any],
) -> None:
    _, sent = await _call(name, args, kwargs, endpoint, answer)
    assert {key: sent.get(key) for key in expected} == expected


async def test_ask_refuses_two_images() -> None:
    async with ScrapeBadger(api_key="test", base_url=BASE) as client:
        with pytest.raises(ValueError, match="at most one"):
            await client.chatgpt.ask.ask(
                "hi", image_url="https://a.test/i.png", image_base64="aGk="
            )


async def test_responses_of_the_stream_endpoints_are_read() -> None:
    """The API answers without a poll interval, and with page and page_size only."""
    monitor, _ = await _call(
        "twitter.stream.get_monitor", ("m1",), {}, "GET /v1/twitter/stream/monitors/m1", MONITOR
    )
    assert monitor.poll_interval_seconds is None
    assert monitor.filter_types == ["original", "reply"]
    assert monitor.estimated_credits_per_day == 30.0

    answer = {"rules": [], "total": 0, "page": 3, "page_size": 10}
    rules, _ = await _call(
        "twitter.stream.list_filter_rules", (), {}, "GET /v1/twitter/stream/filter-rules", answer
    )
    assert (rules.page, rules.page_size, rules.limit, rules.offset) == (3, 10, 10, 20)


async def test_depop_answer_has_the_next_cursor() -> None:
    result, _ = await _call("depop.search", ("nike",), {}, "GET /v1/depop/search", DEPOP)
    assert result.meta.next_cursor == "next"


async def test_instagram_highlight_has_its_stories() -> None:
    answer = {"pk": "1", "title": "Trips", "media_count": 1, "items": [{"pk": "2", "code": "b"}]}
    highlight, _ = await _call(
        "instagram.users.highlight", ("1",), {}, "GET /v1/instagram/highlights/1", answer
    )
    assert [story.pk for story in highlight.items] == ["2"]
