"""Allegro request paths and filters through the SDK transport."""

import httpx
import respx

from scrapebadger import ScrapeBadger

BASE = "https://api.test.scrapebadger.com/v1/allegro"


@respx.mock
async def test_search_offers(client: ScrapeBadger) -> None:
    route = respx.get(f"{BASE}/search").mock(return_value=httpx.Response(200, json={"items": []}))
    assert await client.allegro.search_offers(query="iphone 15", market="cz", page=2) == {
        "items": []
    }
    assert dict(route.calls.last.request.url.params) == {
        "query": "iphone 15",
        "market": "cz",
        "page": "2",
    }


@respx.mock
async def test_negative_ratings(client: ScrapeBadger) -> None:
    route = respx.get(f"{BASE}/sellers/123/ratings").mock(
        return_value=httpx.Response(200, json={"ratings": []})
    )
    await client.allegro.list_seller_ratings("123", recommend=False)
    assert route.calls.last.request.url.params["recommend"] == "false"


@respx.mock
async def test_seller_shop(client: ScrapeBadger) -> None:
    route = respx.get(f"{BASE}/sellers/Auto_Prima/shop").mock(
        return_value=httpx.Response(200, json={"tabs": []})
    )
    await client.allegro.get_seller_shop("Auto_Prima", market="sk")
    assert route.calls.last.request.url.params["market"] == "sk"
