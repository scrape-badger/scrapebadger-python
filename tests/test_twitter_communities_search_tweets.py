"""SCR-756: tweets across communities (``GET /v1/twitter/communities/search_tweets``).

The Top and Latest tabs of X's community search page: a search of tweets across
every community, where each tweet names the community it was posted in. The API
sends ``community_id`` and ``community_name`` next to the usual tweet fields;
the plain ``Tweet`` model would drop them.
"""

from __future__ import annotations

from typing import Any
from unittest.mock import AsyncMock

import pytest

from scrapebadger._internal.client import BaseClient
from scrapebadger._internal.config import ClientConfig
from scrapebadger.twitter import CommunitySearchTweetType, CommunityTweet, CommunityTweetType, Tweet
from scrapebadger.twitter.communities import CommunitiesClient

PATH = "/v1/twitter/communities/search_tweets"


def _tweet(tweet_id: str, community_id: str | None, community_name: str | None) -> dict[str, Any]:
    return {
        "id": tweet_id,
        "text": f"tweet {tweet_id}",
        "username": "someone",
        "view_count": "12",
        "community_id": community_id,
        "community_name": community_name,
    }


@pytest.fixture
def communities() -> CommunitiesClient:
    return CommunitiesClient(BaseClient(ClientConfig(api_key="test_key", max_retries=1)))


async def test_each_tweet_carries_its_community(communities: CommunitiesClient) -> None:
    page: dict[str, Any] = {
        "data": [_tweet("1", "100", "Python"), _tweet("2", None, None)],
        "next_cursor": "NEXT",
    }
    communities._client.get = AsyncMock(return_value=page)  # type: ignore[method-assign]

    result = await communities.search_tweets_across_communities("python")

    assert all(isinstance(t, CommunityTweet) and isinstance(t, Tweet) for t in result.data)
    assert [(t.id, t.community_id, t.community_name) for t in result.data] == [
        ("1", "100", "Python"),
        ("2", None, None),
    ]
    assert result.data[0].text == "tweet 1"
    assert result.next_cursor == "NEXT"


async def test_request_defaults_to_the_top_tab(communities: CommunitiesClient) -> None:
    communities._client.get = AsyncMock(return_value={"data": []})  # type: ignore[method-assign]

    await communities.search_tweets_across_communities("web 3")

    path, kwargs = communities._client.get.call_args[0][0], communities._client.get.call_args[1]
    assert path == PATH
    assert kwargs["params"] == {"query": "web 3", "tweet_type": "Top", "count": 20, "cursor": None}


async def test_latest_tab_count_and_cursor_are_sent(communities: CommunitiesClient) -> None:
    communities._client.get = AsyncMock(return_value={"data": None})  # type: ignore[method-assign]

    result = await communities.search_tweets_across_communities(
        "web 3", tweet_type=CommunitySearchTweetType.LATEST, count=40, cursor="CUR"
    )

    assert communities._client.get.call_args[1]["params"] == {
        "query": "web 3",
        "tweet_type": "Latest",
        "count": 40,
        "cursor": "CUR",
    }
    assert result.data == []
    assert result.next_cursor is None


async def test_all_pages_with_the_tab_and_stops_at_max_items(
    communities: CommunitiesClient,
) -> None:
    pages = [
        {"data": [_tweet("1", "100", "Python"), _tweet("2", "100", "Python")], "next_cursor": "P2"},
        {"data": [_tweet("3", "200", "PyData"), _tweet("4", "200", "PyData")], "next_cursor": None},
    ]
    communities._client.get = AsyncMock(side_effect=pages)  # type: ignore[method-assign]

    got = [
        (t.id, t.community_id)
        async for t in communities.search_tweets_across_communities_all(
            "python", tweet_type=CommunitySearchTweetType.LATEST, max_items=3
        )
    ]

    assert got == [("1", "100"), ("2", "100"), ("3", "200")]
    calls = communities._client.get.call_args_list
    assert [c[0][0] for c in calls] == [PATH, PATH]
    assert calls[0][1]["params"]["tweet_type"] == "Latest"
    assert calls[1][1]["params"]["cursor"] == "P2"


def test_the_search_tab_has_no_media_option() -> None:
    assert [t.value for t in CommunitySearchTweetType] == ["Top", "Latest"]
    # the per-community filter keeps its three values, and is importable as documented
    assert [t.value for t in CommunityTweetType] == ["Top", "Latest", "Media"]


def test_a_plain_tweet_drops_the_community_and_the_new_model_keeps_it() -> None:
    raw = _tweet("1", "100", "Python")
    assert not hasattr(Tweet.model_validate(raw), "community_id")
    assert CommunityTweet.model_validate(raw).community_name == "Python"
