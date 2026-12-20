"""Custom exceptions for the ScrapeBadger SDK.

All exceptions inherit from ScrapeBadgerError, allowing for easy
catching of all SDK-related errors.

Example:
    ```python
    try:
        tweets = await client.twitter.tweets.get_by_id("123456")
    except RateLimitError as e:
        print(f"Too many concurrent requests. Retry after: {e.retry_after}s")
    except AuthenticationError:
        print("Invalid API key")
    except ScrapeBadgerError as e:
        print(f"API error: {e}")
    ```
"""

from __future__ import annotations

from typing import Any


class ScrapeBadgerError(Exception):
    """Base exception for all ScrapeBadger SDK errors.

    Attributes:
        message: Human-readable error description.
        status_code: HTTP status code if applicable.
        response_data: Raw response data from the API.
    """

    def __init__(
        self,
        message: str,
        status_code: int | None = None,
        response_data: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.response_data = response_data or {}

    def __str__(self) -> str:
        if self.status_code:
            return f"[{self.status_code}] {self.message}"
        return self.message

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}({self.message!r}, status_code={self.status_code})"


class AuthenticationError(ScrapeBadgerError):
    """Raised when API key authentication fails.

    This typically occurs when:
    - The API key is missing
    - The API key is invalid or revoked
    - The API key has been disabled

    Example:
        ```python
        from scrapebadger import ScrapeBadger

        # This will raise AuthenticationError
        client = ScrapeBadger(api_key="invalid-key")
        await client.twitter.users.get_by_username("elonmusk")
        ```
    """

    def __init__(
        self,
        message: str = "Invalid or missing API key",
        status_code: int = 401,
        response_data: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, status_code, response_data)


class PermissionDeniedError(ScrapeBadgerError):
    """Raised when the API key is not permitted to call this API (403).

    API keys can be restricted to specific APIs in the dashboard. Calling
    any other API returns ``403`` with ``error: "insufficient_scope"``;
    no credits are charged.

    Attributes:
        required_scope: The API the request needed, e.g. ``"twitter"``.
        allowed_scopes: The APIs this key may call.

    Example:
        ```python
        try:
            await client.twitter.users.get_by_username("elonmusk")
        except PermissionDeniedError as e:
            print(f"Key lacks {e.required_scope}; allowed: {e.allowed_scopes}")
        ```
    """

    def __init__(
        self,
        message: str = "This API key is not permitted to call this API",
        status_code: int = 403,
        response_data: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, status_code, response_data)
        self.required_scope: str | None = self.response_data.get("required_scope")
        self.allowed_scopes: list[str] = list(self.response_data.get("allowed_scopes") or [])


class IPNotAllowedError(PermissionDeniedError):
    """Raised when the API key is restricted to IP addresses and this request
    came from another one (403, ``error: "ip_not_allowed"``). Not charged.

    Attributes:
        client_ip: The address the request came from, as ScrapeBadger saw it
            (None when it was relayed, e.g. through the hosted MCP server).
    """

    def __init__(
        self,
        message: str = "This API key may not be used from this IP address",
        status_code: int = 403,
        response_data: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, status_code, response_data)
        self.client_ip: str | None = self.response_data.get("client_ip")


class RateLimitError(ScrapeBadgerError):
    """Raised for a 429: usually the account is already at its max concurrency.

    Every account has a max concurrency: how many requests it may have in
    flight at the same time, across all of its API keys. A request over that
    number is refused with ``429`` (``error: "concurrency_limit_exceeded"``)
    before it runs, so it is not charged; retry it as soon as one of your
    running requests finishes. Agent trial keys run one call at a time and
    answer ``429`` (``error: "trial_concurrency"``) the same way. Other 429s
    (e.g. ``error: "rate_limited"`` from an endpoint's own cap) raise this
    too; ``response_data["error"]`` tells them apart.

    The SDK does not retry a 429 by itself. Keep the number of requests you
    send at once under ``max_concurrency`` (see the README's "Concurrency"
    section), or wait ``retry_after`` seconds and try again.

    Attributes:
        max_concurrency: How many requests the account may run at once, or
            None when the response did not say (1 for an agent trial key).
        concurrent_requests: How many of its requests were running when this
            one was refused, or None when the response did not say.
        retry_after: Seconds to wait before retrying, from the ``Retry-After``
            header (1 when the header is missing or malformed).

    Example:
        ```python
        try:
            tweets = await client.twitter.tweets.search("python")
        except RateLimitError as e:
            print(f"{e.concurrent_requests}/{e.max_concurrency} requests running")
            await asyncio.sleep(e.retry_after)
        ```
    """

    def __init__(
        self,
        message: str = "Too many concurrent requests",
        status_code: int = 429,
        response_data: dict[str, Any] | None = None,
        *,
        max_concurrency: int | None = None,
        concurrent_requests: int | None = None,
        retry_after: float = 1,
    ) -> None:
        super().__init__(message, status_code, response_data)
        self.max_concurrency = max_concurrency
        self.concurrent_requests = concurrent_requests
        self.retry_after = retry_after


class InsufficientCreditsError(ScrapeBadgerError):
    """Raised when the account has insufficient credits.

    This occurs when your credit balance reaches zero. You'll need
    to purchase more credits to continue making API calls.

    Example:
        ```python
        try:
            tweets = await client.twitter.tweets.search("python")
        except InsufficientCreditsError:
            print("Out of credits! Visit dashboard to purchase more.")
        ```
    """

    def __init__(
        self,
        message: str = "Insufficient credits. Please purchase more credits.",
        status_code: int = 402,
        response_data: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, status_code, response_data)


class NotFoundError(ScrapeBadgerError):
    """Raised when the requested resource is not found.

    This typically occurs when:
    - The tweet/user/list ID doesn't exist
    - The user has been suspended or deleted
    - The content has been removed

    Example:
        ```python
        try:
            user = await client.twitter.users.get_by_username("nonexistent")
        except NotFoundError:
            print("User not found")
        ```
    """

    def __init__(
        self,
        message: str = "Resource not found",
        status_code: int = 404,
        response_data: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, status_code, response_data)


class ValidationError(ScrapeBadgerError):
    """Raised when request parameters are invalid.

    This occurs when:
    - Required parameters are missing
    - Parameter values are out of valid range
    - Parameter types are incorrect

    Example:
        ```python
        try:
            # Empty query will raise ValidationError
            tweets = await client.twitter.tweets.search("")
        except ValidationError as e:
            print(f"Invalid parameters: {e}")
        ```
    """

    def __init__(
        self,
        message: str = "Invalid request parameters",
        status_code: int = 422,
        response_data: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, status_code, response_data)


class BlockedError(ValidationError):
    """Raised when the Web Scraping API reports the target blocked the request.

    A ``422`` with ``error == "blocking_page_detected"``: every retry hit an
    anti-bot wall. It subclasses :class:`ValidationError`, so existing
    ``except ValidationError`` handlers keep catching it. Blocked requests are
    not charged.

    Attributes:
        block_kind: The wall's class: ``"antibot"``, ``"captcha"``,
            ``"rate_limit"``, ``"ip_ban"``, ``"geo_block"``, ``"auth_wall"``,
            ``"empty"`` or ``"other"`` (``None`` on older responses).
        vendor: The protection vendor that served it, e.g. ``"cloudflare"``,
            ``"datadome"``, ``"akamai"``, ``"aws_waf"`` (``None`` when unknown).
        captcha: The CAPTCHA gating the page when ``block_kind == "captcha"``:
            ``system``, ``version``, ``gate``, ``solvable`` and ``params``
            (e.g. ``sitekey``), else ``None``.
        data: The scrape result the API returned with the block.

    Example:
        ```python
        try:
            page = await client.web.scrape("https://example.com")
        except BlockedError as e:
            print(e.block_kind, e.vendor)
            if e.captcha:
                print(e.captcha["system"], e.captcha.get("params"))
        ```
    """

    @property
    def block_kind(self) -> str | None:
        return self.response_data.get("block_kind")

    @property
    def vendor(self) -> str | None:
        return self.response_data.get("vendor")

    @property
    def captcha(self) -> dict[str, Any] | None:
        return self.response_data.get("captcha")

    @property
    def data(self) -> dict[str, Any] | None:
        return self.response_data.get("data")


class DedicatedAPIRequiredError(ScrapeBadgerError):
    """Raised when the Web Scraping API refers a page to a dedicated API.

    A ``406`` with ``error == "use_dedicated_api"``: the page is on a site
    whose ScrapeBadger API reads the site's data directly (for example X,
    TikTok or Instagram), so the Web Scraping API does not fetch it. Call
    that API instead. The request was not charged, and retrying it gives the
    same answer.

    Attributes:
        dedicated_api: The API to use: ``"twitter"``, ``"tiktok"`` or
            ``"instagram"``.
        docs_url: The API's documentation.
        url: The page that was requested.

    Example:
        ```python
        try:
            page = await client.web.scrape("https://x.com/someone")
        except DedicatedAPIRequiredError as e:
            print(f"Use the {e.dedicated_api} API: {e.docs_url}")
        ```
    """

    def __init__(
        self,
        message: str = "Use the dedicated API for this site",
        status_code: int = 406,
        response_data: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, status_code, response_data)

    @property
    def dedicated_api(self) -> str | None:
        return self.response_data.get("dedicated_api")

    @property
    def docs_url(self) -> str | None:
        return self.response_data.get("docs_url")

    @property
    def url(self) -> str | None:
        return self.response_data.get("url")


class ServerError(ScrapeBadgerError):
    """Raised when the server encounters an error.

    This indicates an issue on the ScrapeBadger server side.
    These are typically temporary and can be retried.

    Example:
        ```python
        import asyncio
        from scrapebadger import ServerError

        async def fetch_with_retry(client, retries=3):
            for attempt in range(retries):
                try:
                    return await client.twitter.users.get_by_username("elonmusk")
                except ServerError:
                    if attempt < retries - 1:
                        await asyncio.sleep(2 ** attempt)  # Exponential backoff
                    else:
                        raise
        ```
    """

    def __init__(
        self,
        message: str = "Server error occurred",
        status_code: int = 500,
        response_data: dict[str, Any] | None = None,
    ) -> None:
        super().__init__(message, status_code, response_data)


class AsyncRequestTimeoutError(ScrapeBadgerError, TimeoutError):
    """Raised when ``requests.wait`` gives up before the call completed.

    The call itself keeps running and is billed once when it completes: keep
    polling ``request_id`` (free) or wait for its webhook. Never re-submit it.
    Also a ``TimeoutError``, so ``except TimeoutError`` catches it.

    Attributes:
        request_id: The request that was still running.
        timeout: The ``timeout`` that ran out, in seconds.

    Example:
        ```python
        from scrapebadger import AsyncRequestTimeoutError

        try:
            done = await client.requests.wait(request_id, timeout=120)
        except AsyncRequestTimeoutError as e:
            print(f"{e.request_id} still running; poll it again later")
        ```
    """

    def __init__(
        self,
        message: str = "The async request is still running",
        status_code: int | None = None,
        response_data: dict[str, Any] | None = None,
        *,
        request_id: str = "",
        timeout: float | None = None,
    ) -> None:
        super().__init__(message, status_code, response_data)
        self.request_id = request_id
        self.timeout = timeout


class WebSocketStreamError(ScrapeBadgerError):
    """Raised when the WebSocket stream connection fails or is terminated.

    Attributes:
        code: WebSocket close code or server error code (4001, 4003, etc.).
              None if the error is a network-level failure.

    Common codes:
        4001 -- Invalid or missing API key (auth failure)
        4003 -- Connection limit exceeded (max 5 per API key)
        1001 -- Server closed due to pong timeout

    Example:
        ```python
        from scrapebadger import WebSocketStreamError

        try:
            async with client.twitter.stream.connect() as events:
                async for event in events:
                    ...
        except WebSocketStreamError as e:
            if e.code == 4001:
                print("API key rejected -- check your key")
            else:
                print(f"Stream error: {e}")
        ```
    """

    def __init__(
        self,
        message: str = "WebSocket stream error",
        status_code: int | None = None,
        response_data: dict[str, Any] | None = None,
        *,
        code: int | None = None,
    ) -> None:
        super().__init__(message, status_code, response_data)
        self.code = code
