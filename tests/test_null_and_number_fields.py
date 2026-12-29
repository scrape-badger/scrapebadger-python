"""X and Instagram send ``null`` flags and numeric ids; neither may fail a page."""

from __future__ import annotations

import pytest
from pydantic import ValidationError

from scrapebadger.instagram.models import Comment, Media
from scrapebadger.leboncoin.models import SellerResponse
from scrapebadger.twitter.models import Tweet


def test_null_flags_and_counts_take_the_default() -> None:
    tweet = Tweet.model_validate(
        {"id": "1", "text": "hi", "bookmarked": None, "favorite_count": None, "lang": None}
    )
    assert tweet.bookmarked is False
    assert tweet.favorite_count == 0
    assert tweet.lang is None  # a field that may be None keeps the null


def test_a_wrong_type_or_a_missing_id_still_fails() -> None:
    with pytest.raises(ValidationError):
        Tweet.model_validate({"id": "1", "text": "hi", "bookmarked": {"a": 1}})
    with pytest.raises(ValidationError):
        Media.model_validate({"pk": None})


def test_instagram_media_pk_is_read_as_a_string() -> None:
    media = Media.model_validate(
        {"pk": 4047129633062088525, "code": "DgqSvVqn29N", "usertags": None, "like_count": None}
    )
    assert media.pk == "4047129633062088525"
    assert media.usertags == []
    assert media.like_count == 0


def test_instagram_comment_dates() -> None:
    comment = Comment.model_validate(
        {
            "pk": "18361142998175388",
            "created_at_utc": "2026-12-07T21:11:41Z",
            "created_at_utc_utc": 1796677901.0,
        }
    )
    assert comment.created_at == "2026-12-07T21:11:41Z"
    assert comment.created_at_utc == 1796677901.0
    documented = Comment.model_validate({"pk": "1", "created_at": "x", "created_at_utc": 5.0})
    assert (documented.created_at, documented.created_at_utc) == ("x", 5.0)


def test_leboncoin_opening_hours_may_be_text() -> None:
    hours = "Lundi au Samedi de 8h30 à 18h30"
    response = SellerResponse.model_validate({"seller": {"user_id": "u", "opening_hours": hours}})
    assert response.seller.opening_hours == hours
