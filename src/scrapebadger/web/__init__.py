"""Web scraping module for ScrapeBadger SDK."""

from scrapebadger.web.client import WebClient
from scrapebadger.web.models import (
    DetectResult,
    ExtractResult,
    HostPreset,
    PresetReport,
    PresetSettings,
    ScrapeResult,
    ScreenshotResult,
)

__all__ = [
    "DetectResult",
    "ExtractResult",
    "HostPreset",
    "PresetReport",
    "PresetSettings",
    "ScrapeResult",
    "ScreenshotResult",
    "WebClient",
]
