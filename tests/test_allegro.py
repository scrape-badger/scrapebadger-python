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


@respx.mock
async def test_marketplace_navigation(client: ScrapeBadger) -> None:
    product = "3a7c61de-9af0-4d0d-b4b3-17c21650e362"
    paths = [
        "suggestions",
        "categories/telefony-165",
        "sellers/Auto_Prima/offers",
        "sellers/Auto_Prima/summary",
        f"products/bosch-{product}/offers",
        "offers/18553287646",
        "offers/18553287646/reviews",
        f"products/{product}/representative-offer",
        f"products/{product}/reviews",
    ]
    routes = [
        respx.get(f"{BASE}/{path}").mock(return_value=httpx.Response(200, json={"market": "cz"}))
        for path in paths
    ]
    api = client.allegro
    await api.get_suggestions(query="iphone", market="cz")
    await api.browse_category("telefony-165", market="cz", page=2)
    await api.get_seller_offers("Auto_Prima", market="cz")
    await api.get_seller_summary("Auto_Prima", market="cz")
    await api.get_product_offers(f"bosch-{product}", market="cz")
    await api.get_offer("18553287646", market="cz")
    await api.get_product_reviews("18553287646", market="cz")
    await api.get_representative_offer(product, market="cz")
    await api.list_product_reviews(
        product, market="cz", rating="4", sort="newest", feature_id="123", sentiment="positive"
    )
    assert routes[-1].calls.last.request.url.params["feature_id"] == "123"
    assert routes[-1].calls.last.request.url.params["sentiment"] == "positive"
    for route in routes:
        assert route.call_count == 1
        assert route.calls.last.request.url.params["market"] == "cz"
    assert routes[-1].calls.last.request.url.params["rating"] == "4"
