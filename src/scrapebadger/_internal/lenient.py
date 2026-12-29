"""Shared base for models of sites that send ``null`` where they mean "not set"."""

from __future__ import annotations

from typing import Any, get_args

from pydantic import BaseModel, model_validator


class NullTolerantModel(BaseModel):
    """Reads ``null`` as "not sent" for a field that has a default and no ``None`` in its type.

    X and Instagram drop a flag or a count from some items and send it as
    ``null``. ``bookmarked: bool = False`` then failed validation, and one such
    tweet raised for the whole page. Only ``null`` is dropped: a value of the
    wrong type still fails.
    """

    @model_validator(mode="before")
    @classmethod
    def _null_is_not_sent(cls, data: Any) -> Any:
        if not isinstance(data, dict) or None not in data.values():
            return data
        drop = {
            key
            for name, field in cls.model_fields.items()
            if not field.is_required() and not _allows_none(field.annotation)
            for key in (name, field.alias)
        }
        return {k: v for k, v in data.items() if v is not None or k not in drop}


def _allows_none(annotation: Any) -> bool:
    return annotation in (Any, None, type(None)) or type(None) in get_args(annotation)
