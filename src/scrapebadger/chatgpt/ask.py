"""ChatGPT Ask API client.

Sends a prompt to the real chatgpt.com and returns the answer as structured
JSON, including the web sources ChatGPT cited.
"""

from __future__ import annotations

from typing import TYPE_CHECKING, Literal

from scrapebadger.chatgpt.models import AskResponse

if TYPE_CHECKING:
    from scrapebadger._internal.client import BaseClient

WebSearchMode = Literal["auto", "force", "off"]


class AskClient:
    """Client for the ChatGPT ask endpoint.

    Example:
        ```python
        async with ScrapeBadger(api_key="key") as client:
            result = await client.chatgpt.ask.ask("best running shoes 2026")
            print(result.answer)
            for citation in result.citations:
                print(f"{citation.domain}: {citation.url}")
        ```
    """

    def __init__(self, client: BaseClient) -> None:
        """Initialize ask client.

        Args:
            client: The base HTTP client.
        """
        self._client = client

    async def ask(
        self,
        prompt: str,
        *,
        country: str = "US",
        web_search: WebSearchMode = "auto",
        image_url: str | None = None,
        image_base64: str | None = None,
    ) -> AskResponse:
        """Ask ChatGPT a question and get the answer with its sources.

        Typical latency is 20-25s ungrounded, 30-70s with web search.

        Args:
            prompt: The prompt to send. Maximum 4096 characters.
            country: ISO-3166 alpha-2 egress country. Defaults to "US".
            web_search: Whether ChatGPT should browse — "auto", "force", or
                "off". Defaults to "auto".
            image_url: Public http(s) URL of an image to attach. ChatGPT looks
                at the picture and answers about it (JPEG/PNG/GIF/WEBP/BMP, up
                to 5 MB). An image ask takes noticeably longer — allow 90-150s.
                It will NOT generate an image: anonymous chatgpt.com gates that
                behind a login.
            image_base64: The image to attach, base64-encoded, instead of
                ``image_url``. The request is then sent as a POST.

        Returns:
            The answer, its citations, and the full retrieved search set.

        Raises:
            ValueError: If both ``image_url`` and ``image_base64`` are given.

        Example:
            ```python
            result = await client.chatgpt.ask.ask(
                "what is the best CRM for a 10-person startup?",
                country="GB",
                web_search="force",
            )
            print(result.web_search_triggered, result.model)
            for source in result.search_results:
                print(f"{'*' if source.cited else ' '} {source.url}")
            ```
        """
        if image_url and image_base64:
            msg = "provide at most one of image_url or image_base64"
            raise ValueError(msg)
        params: dict[str, object] = {
            "prompt": prompt,
            "country": country,
            "web_search": web_search,
        }
        if image_url is not None:
            params["image_url"] = image_url
        if image_base64 is not None:
            params["image_base64"] = image_base64
            response = await self._client.post("/v1/chatgpt/ask", json=params)
            return AskResponse.model_validate(response)
        response = await self._client.get("/v1/chatgpt/ask", params=params)
        return AskResponse.model_validate(response)
