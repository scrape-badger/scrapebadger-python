"""follower_ids and following_ids: the ids and the cursor the API answers with."""

import httpx
import pytest
import respx

from scrapebadger import ScrapeBadger

ANSWER = {"data": {"user_ids": ["1700000000000000001", "12"]}, "next_cursor": "1800000000000000001"}


@pytest.mark.parametrize("which", ["follower", "following"])
@respx.mock
async def test_ids_and_cursor(which: str) -> None:
    respx.get(f"https://example.test/v1/twitter/users/nasa/{which}_ids").mock(
        return_value=httpx.Response(200, json=ANSWER)
    )
    async with ScrapeBadger(api_key="test", base_url="https://example.test") as client:
        page = await getattr(client.twitter.users, f"get_{which}_ids")("nasa")
    assert page.ids == ["1700000000000000001", "12"]
    assert page.next_cursor == "1800000000000000001"
