"""Pydantic models for web scraping API responses."""

from __future__ import annotations

import base64
from pathlib import Path
from typing import TYPE_CHECKING, Any

from pydantic import BaseModel, ConfigDict, Field

if TYPE_CHECKING:
    import os


class PresetSettings(BaseModel):
    """The settings recommended for a site."""

    model_config = ConfigDict(frozen=True)

    engine: str = "auto"
    """``http`` (a plain request), ``browser`` or ``auto``."""
    proxy_tier: str = "simple"
    country: str | None = None
    anti_bot: bool = False
    credits: int = 0
    """What a plain request with these settings usually costs."""


class HostPreset(BaseModel):
    """A site's preset, from ``web.preset()``."""

    model_config = ConfigDict(frozen=True)

    host: str = ""
    mode: str = "none"
    """``none``, ``recommended`` (your own parameters win over it) or
    ``enforced`` (the settings in ``locked`` always apply)."""
    locked: list[str] = Field(default_factory=list)
    """What a request cannot change here: ``engine``, ``proxy``, ``country``,
    ``headers``."""
    preset: PresetSettings | None = None
    rendering: PresetSettings | None = None
    """What a request that renders runs on instead, on a site whose preset is a
    plain request. None when nothing special is known."""
    success_rate: float | None = None
    """Share of recent requests with the preset that returned the page (0 to 1).
    None when there were too few."""
    requests: int = 0


class PresetReport(BaseModel):
    """What a site's preset did to one request."""

    model_config = ConfigDict(frozen=True)

    mode: str = "none"
    applied: bool = False
    used: dict[str, Any] = Field(default_factory=dict)
    """The ``engine``, ``proxy_tier`` and ``country`` that fetched the page."""
    ignored: list[dict[str, Any]] = Field(default_factory=list)
    """Your parameters that were not used here: ``param`` and ``reason``."""
    recommended: PresetSettings | None = None


class ScrapeResult(BaseModel):
    """Result from a web scrape request."""

    model_config = ConfigDict(frozen=True)

    success: bool = True
    url: str = ""
    status_code: int = 0
    content: str | None = None
    content_base64: str | None = None
    """Base64 body for a binary target (image/PDF/archive). Set instead of
    ``content``, which is None there — binary bytes have no text form."""
    is_binary: bool = False
    content_type: str | None = None
    content_bytes: bytes | None = None
    """Undecoded response body. Only set when ``raw_content=True`` — that mode
    returns the body itself rather than a JSON envelope. Write it straight to a
    file; do not decode it, the payload may be an image or a PDF."""
    format: str = "html"
    engine_used: str | None = None
    credits_used: int = 0
    duration_ms: int = 0
    retries_used: int = 0
    content_length: int = 0
    screenshot_url: str | None = None
    video_url: str | None = None
    headers: dict[str, str] = Field(default_factory=dict)
    blocking_detected: bool = False
    blocking_details: dict[str, Any] | None = None
    antibot_systems: list[dict[str, Any]] = Field(default_factory=list)
    captcha_systems: list[dict[str, Any]] = Field(default_factory=list)
    anti_bot_solved: bool = False
    solver_used: str | None = None
    ai_extraction: dict[str, Any] | str | list[Any] | None = None
    ai_model: str | None = None
    ai_error: str | None = None
    wait_for_found: bool | None = None
    """Whether the ``wait_for`` selector appeared within ``wait_timeout``. None
    when no ``wait_for`` was requested. A miss never arrives as a success — the
    API answers ``422 wait_for_timeout`` and nothing is charged."""
    js_scenario_report: list[dict[str, Any]] | None = None
    """One entry per executed ``js_scenario`` step, in order: ``step``,
    ``action``, ``selector``, ``ok``, ``error``, ``url`` (the page URL right
    after the step). Execution stops at the first failed step; a failed step is
    a free ``422 js_scenario_failed``. None when no scenario ran."""
    requested_url: str | None = None
    """The URL as you sent it. ``url`` is the page it ended on."""
    initial_status_code: int | None = None
    """Status of the first answer: 301 for a redirected URL, whose page has its
    own in ``status_code``."""
    redirects: list[dict[str, Any]] = Field(default_factory=list)
    """The redirects before the page, in order: ``url`` and ``status_code``."""
    preset: PresetReport | None = None
    """What the site's preset did to this request. None with ``raw_content=True``."""


class DetectResult(BaseModel):
    """Result from an anti-bot detection request."""

    model_config = ConfigDict(frozen=True)

    url: str = ""
    antibot_systems: list[dict[str, Any]] = Field(default_factory=list)
    captcha_systems: list[dict[str, Any]] = Field(default_factory=list)
    is_blocked: bool = False
    blocking_type: str | None = None
    recommendation: str | None = None
    credits_used: int = 0
    duration_ms: int = 0


class ScreenshotResult(BaseModel):
    """Result from a screenshot request."""

    model_config = ConfigDict(frozen=True)

    success: bool = True
    url: str = ""
    status_code: int = 0
    content_type: str = "image/png"
    screenshot: str = ""
    """The PNG, base64-encoded (no ``data:`` prefix). ``png`` decodes it and
    ``save()`` writes it to a file."""
    engine_used: str | None = None
    credits_used: int = 0
    duration_ms: int = 0

    @property
    def png(self) -> bytes:
        """The screenshot as raw PNG bytes."""
        return base64.b64decode(self.screenshot)

    def save(self, path: str | os.PathLike[str]) -> Path:
        """Write the PNG to ``path`` and return it as a ``Path``."""
        target = Path(path)
        target.write_bytes(self.png)
        return target


class ExtractResult(BaseModel):
    """Result from a structured-data extraction request."""

    model_config = ConfigDict(frozen=True)

    success: bool = True
    url: str = ""
    status_code: int = 0
    data: dict[str, Any] | None = None
    """One key per ``extract_rules`` field: the first match as a string, a list
    with ``all: True``, or None when nothing matched. None when no
    ``extract_rules`` were given."""
    ai_extraction: dict[str, Any] | str | list[Any] | None = None
    """The AI's JSON answer to ``ai_extract_rules`` / ``ai_query``. None when no
    AI was requested."""
    ai_model: str | None = None
    ai_error: str | None = None
    """Why AI extraction failed, when it did. Selector results in ``data`` are
    still returned."""
    engine_used: str | None = None
    credits_used: int = 0
    duration_ms: int = 0
