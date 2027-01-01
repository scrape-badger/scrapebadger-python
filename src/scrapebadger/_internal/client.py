"""Base HTTP client for the ScrapeBadger SDK."""

from __future__ import annotations

import asyncio
import logging
import math
import time
from datetime import timezone
from email.utils import parsedate_to_datetime
from typing import TYPE_CHECKING, Any, TypeVar

import httpx

from scrapebadger._internal.exceptions import (
    AuthenticationError,
    BlockedError,
    DedicatedAPIRequiredError,
    InsufficientCreditsError,
    IPNotAllowedError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitError,
    ScrapeBadgerError,
    ServerError,
    ValidationError,
)

logger = logging.getLogger("scrapebadger")

# Transport-level failures worth retrying: timeouts (connect/read/write/pool),
# network errors, a server dropping a pooled connection mid-request, and proxy
# hiccups. Deliberately excludes UnsupportedProtocol and LocalProtocolError —
# those are caller/config mistakes that no amount of retrying will fix.
RETRYABLE_TRANSPORT_ERRORS = (
    httpx.TimeoutException,
    httpx.NetworkError,
    httpx.RemoteProtocolError,
    httpx.ProxyError,
)

# The subset raised before the request reached the server: safe to retry even for a
# call that must not run twice (an async submit without an Idempotency-Key).
UNSENT_TRANSPORT_ERRORS = (
    httpx.ConnectError,
    httpx.ConnectTimeout,
    httpx.PoolTimeout,
    httpx.ProxyError,
)

if TYPE_CHECKING:
    from collections.abc import Mapping
    from types import TracebackType

    from scrapebadger._internal.config import ClientConfig

T = TypeVar("T")

# 429 bodies that mean "every concurrency slot is in use": retried by default.
_CONCURRENCY_ERRORS = frozenset({"concurrency_limit_exceeded", "trial_concurrency"})

# User agent for SDK requests
SDK_VERSION = "0.106.0"
USER_AGENT = f"scrapebadger-python/{SDK_VERSION}"


def _retry_after_seconds(response: httpx.Response, default: int) -> int:
    """Read delay-seconds or an HTTP-date; malformed headers use the caller's fallback."""
    value = response.headers.get("Retry-After", "").strip()
    try:
        if value.isascii() and value.isdecimal():
            delay = int(value)
        else:
            retry_at = parsedate_to_datetime(value)
            # The obsolete asctime HTTP-date form has no explicit timezone.
            if retry_at.tzinfo is None:
                retry_at = retry_at.replace(tzinfo=timezone.utc)
            delay = max(0, math.ceil(retry_at.timestamp() - time.time()))
        if math.isfinite(delay):
            return delay
    except (OverflowError, TypeError, ValueError):
        pass
    return default


def _int_or_none(value: Any) -> int | None:
    """An integer field of an error body, or None when it is missing or not an integer."""
    if isinstance(value, bool) or not isinstance(value, int):
        return None
    return value


class BaseClient:
    """Base HTTP client with retry logic and error handling.

    This client handles all HTTP communication with the ScrapeBadger API,
    including authentication, retries, and error mapping.

    The client should be used as an async context manager to ensure
    proper resource cleanup:

    Example:
        ```python
        async with BaseClient(config) as client:
            response = await client.get("/v1/twitter/users/elonmusk/by_username")
        ```
    """

    def __init__(self, config: ClientConfig) -> None:
        """Initialize the base client.

        Args:
            config: Client configuration including API key and options.
        """
        self._config = config
        self._client: httpx.AsyncClient | None = None

    @property
    def config(self) -> ClientConfig:
        """Get the client configuration."""
        return self._config

    async def _get_client(self) -> httpx.AsyncClient:
        """Get or create the HTTP client."""
        if self._client is None or self._client.is_closed:
            timeout = httpx.Timeout(
                timeout=self._config.timeout,
                connect=self._config.connect_timeout,
            )
            headers = {
                "User-Agent": USER_AGENT,
                "Accept": "application/json",
                "x-api-key": self._config.api_key,
                **self._config.headers,
            }
            self._client = httpx.AsyncClient(
                base_url=self._config.base_url,
                timeout=timeout,
                headers=headers,
            )
        return self._client

    async def close(self) -> None:
        """Close the HTTP client and release resources."""
        if self._client is not None and not self._client.is_closed:
            await self._client.aclose()
            self._client = None

    async def __aenter__(self) -> BaseClient:
        """Enter async context manager."""
        await self._get_client()
        return self

    async def __aexit__(
        self,
        exc_type: type[BaseException] | None,
        exc_val: BaseException | None,
        exc_tb: TracebackType | None,
    ) -> None:
        """Exit async context manager."""
        await self.close()

    def _handle_error_response(
        self,
        response: httpx.Response,
        data: dict[str, Any] | None = None,
    ) -> None:
        """Handle error responses and raise appropriate exceptions.

        Args:
            response: The HTTP response object.
            data: Parsed response data if available.

        Raises:
            AuthenticationError: For 401 responses.
            InsufficientCreditsError: For 402 responses.
            PermissionDeniedError: For 403 responses from a key restricted
                away from the API it called.
            NotFoundError: For 404 responses.
            DedicatedAPIRequiredError: For a 406 use_dedicated_api (web
                scraping: the page's site has its own API).
            BlockedError: For a 422 blocking_page_detected (web scraping).
            ValidationError: For other 422 responses.
            RateLimitError: For 429 responses.
            ServerError: For 5xx responses.
            ScrapeBadgerError: For other error responses.
        """
        status_code = response.status_code
        data = data or {}

        # Extract error message from response
        message = data.get("detail", data.get("error", response.reason_phrase))
        if isinstance(message, list):
            # Handle FastAPI validation errors
            errors = [f"{e.get('loc', [])}: {e.get('msg', '')}" for e in message]
            message = "; ".join(errors)

        if status_code == 401:
            raise AuthenticationError(message, status_code, data)

        if status_code == 402:
            raise InsufficientCreditsError(message, status_code, data)

        if status_code == 403 and data.get("error") == "ip_not_allowed":
            raise IPNotAllowedError(message, status_code, data)

        # full_access_required: the webhook secret and deliveries need a key that may
        # call every API, not one limited to a few.
        if status_code == 403 and data.get("error") in (
            "insufficient_scope",
            "full_access_required",
        ):
            raise PermissionDeniedError(message, status_code, data)

        if status_code == 404:
            raise NotFoundError(message, status_code, data)

        if status_code == 406 and data.get("error") == "use_dedicated_api":
            raise DedicatedAPIRequiredError(message, status_code, data)

        if status_code == 422 and data.get("error") == "blocking_page_detected":
            raise BlockedError(message, status_code, data)

        if status_code == 422:
            raise ValidationError(message, status_code, data)

        if status_code == 429:
            max_concurrency = _int_or_none(data.get("max_concurrency"))
            if max_concurrency is None and data.get("error") == "trial_concurrency":
                max_concurrency = 1  # agent trial keys run one call at a time
            raise RateLimitError(
                message,
                status_code,
                data,
                max_concurrency=max_concurrency,
                concurrent_requests=_int_or_none(data.get("concurrent_requests")),
                retry_after=_retry_after_seconds(response, default=1),
            )

        if status_code >= 500:
            raise ServerError(message, status_code, data)

        raise ScrapeBadgerError(message, status_code, data)

    async def _execute_request(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        json: Any = None,
        headers: Mapping[str, str] | None = None,
    ) -> httpx.Response:
        """Execute a single HTTP request without any retry logic.

        Args:
            method: HTTP method (GET, POST, etc.).
            path: API endpoint path.
            params: Query parameters.
            json: JSON body for POST/PUT requests.
            headers: Extra request headers for this call only.

        Returns:
            The raw httpx.Response.
        """
        client = await self._get_client()
        return await client.request(
            method=method,
            url=path,
            params=params,
            json=json,
            headers=headers,
        )

    async def _send(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        json: Any = None,
        headers: Mapping[str, str] | None = None,
        retry_status: bool = True,
        retry_transport: tuple[type[Exception], ...] = RETRYABLE_TRANSPORT_ERRORS,
    ) -> httpx.Response:
        """Send a request with the retry policy and error mapping; return the raw response.

        The shared retry loop behind every call. A 4xx/5xx response raises the
        matching ``ScrapeBadgerError`` subclass; anything below 400 is returned
        undecoded.

        Args:
            method: HTTP method (GET, POST, etc.).
            path: API endpoint path.
            params: Query parameters (None values are dropped).
            json: JSON body.
            headers: Extra request headers for this call only.
            retry_status: Retry the configured ``retry_on_status`` codes. Off for
                reads of a stored result, whose status can't change. An
                idempotent replay (``Idempotent-Replayed: true``) is a stored
                result too and is never retried.
            retry_transport: Transport errors to retry. ``UNSENT_TRANSPORT_ERRORS``
                for a call that would run (and bill) a second time if the first
                attempt got through.

        Returns:
            The raw httpx.Response (status below 400).

        Raises:
            ScrapeBadgerError: For API errors.
            httpx.RequestError: For network errors after retries exhausted.
        """
        # Filter out None values from params
        if params:
            params = {k: v for k, v in params.items() if v is not None}

        last_exception: Exception | None = None
        for attempt in range(self._config.max_retries + 1):
            try:
                response = await self._execute_request(
                    method, path, params=params, json=json, headers=headers
                )

                # Check for errors
                if response.status_code >= 400:
                    try:
                        data: Any = response.json()
                    except Exception:
                        data = {}
                    if not isinstance(data, dict):
                        data = {}

                    replayed = (
                        response.headers.get("Idempotent-Replayed", "").strip().lower() == "true"
                    )
                    # A concurrency 429 is refused before anything runs or bills,
                    # so it is always safe to retry once a slot frees up.
                    concurrency_full = (
                        response.status_code == 429 and data.get("error") in _CONCURRENCY_ERRORS
                    )
                    # Don't retry client errors (except specific status codes)
                    if (
                        not retry_status
                        or replayed
                        or (
                            response.status_code not in self._config.retry_on_status
                            and not concurrency_full
                        )
                    ):
                        self._handle_error_response(response, data)

                    # Retry on configured status codes
                    if attempt < self._config.max_retries:
                        if concurrency_full:
                            # Slots free as requests finish: poll briskly, not 2**n.
                            delay = max(
                                _retry_after_seconds(response, default=1), min(2**attempt, 10)
                            )
                        else:
                            delay = max(2**attempt, _retry_after_seconds(response, default=0))
                        logger.warning(
                            "⚠ %s %s — retrying in %ss (attempt %d/%d)",
                            response.status_code,
                            response.reason_phrase,
                            delay,
                            attempt + 1,
                            self._config.max_retries,
                        )
                        await asyncio.sleep(delay)
                        continue

                    self._handle_error_response(response, data)

                return response

            except RETRYABLE_TRANSPORT_ERRORS as e:
                last_exception = e
                if isinstance(e, retry_transport) and attempt < self._config.max_retries:
                    delay = 2**attempt
                    error_type = type(e).__name__
                    logger.warning(
                        "⚠ %s — retrying in %ss (attempt %d/%d)",
                        error_type,
                        delay,
                        attempt + 1,
                        self._config.max_retries,
                    )
                    await asyncio.sleep(delay)
                    continue
                raise

        # Should not reach here, but just in case
        if last_exception:
            raise last_exception
        msg = "Request failed after retries"
        raise ScrapeBadgerError(msg)

    async def _request_with_retry(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> tuple[dict[str, Any], dict[str, str]]:
        """Make an HTTP request with retry logic, returning data and headers.

        Args:
            method: HTTP method (GET, POST, etc.).
            path: API endpoint path.
            params: Query parameters.
            json: JSON body for POST/PUT requests.

        Returns:
            A (data, headers) tuple where data is the parsed JSON response and
            headers is a dict of response header name → value strings.

        Raises:
            ScrapeBadgerError: For API errors.
            httpx.RequestError: For network errors after retries exhausted.
        """
        data, headers, _ = await self._request_with_status(method, path, params=params, json=json)
        return data, headers

    async def _request_with_status(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> tuple[dict[str, Any], dict[str, str], int]:
        """Make an HTTP request with retry logic, returning data, headers and status.

        For endpoints whose 2xx status carries meaning — ``/v1/requests/{id}``
        answers 202 while the call is still running and the original status
        once it finished.

        Args:
            method: HTTP method (GET, POST, etc.).
            path: API endpoint path.
            params: Query parameters.
            json: JSON body for POST/PUT requests.

        Returns:
            A (data, headers, status_code) tuple.

        Raises:
            ScrapeBadgerError: For API errors.
            httpx.RequestError: For network errors after retries exhausted.
        """
        response = await self._send(method, path, params=params, json=json)

        # Parse response body
        try:
            data: dict[str, Any] = response.json()
        except Exception:
            data = {}

        # Check for application-level errors in response
        # (bare JSON array bodies, e.g. /markets, have no .get)
        if isinstance(data, dict) and data.get("error"):
            raise ScrapeBadgerError(
                data["error"],
                response.status_code,
                data,
            )

        # Build a plain dict of headers for the caller
        return data, dict(response.headers), response.status_code

    async def _request(
        self,
        method: str,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Make an HTTP request with retry logic.

        Args:
            method: HTTP method (GET, POST, etc.).
            path: API endpoint path.
            params: Query parameters.
            json: JSON body for POST/PUT requests.

        Returns:
            Parsed JSON response as a dictionary.

        Raises:
            ScrapeBadgerError: For API errors.
            httpx.RequestError: For network errors after retries exhausted.
        """
        data, _ = await self._request_with_retry(method, path, params=params, json=json)
        return data

    async def get(
        self,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Make a GET request.

        Args:
            path: API endpoint path.
            params: Query parameters.

        Returns:
            Parsed JSON response.
        """
        return await self._request("GET", path, params=params)

    async def get_with_headers(
        self,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
    ) -> tuple[dict[str, Any], dict[str, str]]:
        """Make a GET request, returning both the JSON data and response headers.

        Args:
            path: API endpoint path.
            params: Query parameters.

        Returns:
            A (data, headers) tuple. ``data`` is the parsed JSON response;
            ``headers`` is a plain dict of response header name → value strings,
            with lowercase names (e.g. ``{"x-concurrency-remaining": "4", ...}``).
        """
        return await self._request_with_retry("GET", path, params=params)

    async def get_raw(
        self,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
    ) -> tuple[bytes, dict[str, str], int]:
        """GET and return the undecoded response body.

        Used by Google Search with ``output=html``. Preserves the body while
        retaining the normal authentication, retries, and API error handling.

        Returns ``(body_bytes, headers, status_code)``. Bytes, not text: the
        body may be an image or a PDF, and decoding it would corrupt it.

        Raises:
            ScrapeBadgerError: For API errors.
        """
        # Leave out None values, as _request does; httpx would send them as empty strings.
        sent = {k: v for k, v in (params or {}).items() if v is not None}
        response = await self._execute_request("GET", path, params=sent)

        if response.status_code >= 400:
            try:
                data: dict[str, Any] = response.json()
            except Exception:
                data = {}
            self._handle_error_response(response, data)

        return response.content, dict(response.headers), response.status_code

    async def post_raw(
        self,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> tuple[bytes, dict[str, str], int]:
        """POST and return the undecoded response body.

        For endpoints that answer with something other than JSON — currently
        ``/v1/web/scrape`` with ``raw_content: true``, which streams the scraped
        body itself. The normal path calls ``response.json()`` and falls back to
        ``{}``, so a raw response came back as an empty result with no error.

        Returns ``(body_bytes, headers, status_code)``. Bytes, not text: the
        body may be an image or a PDF, and decoding it would corrupt it.

        Raises:
            ScrapeBadgerError: For API errors.
        """
        response = await self._execute_request("POST", path, params=params, json=json)

        if response.status_code >= 400:
            try:
                data: dict[str, Any] = response.json()
            except Exception:
                data = {}
            self._handle_error_response(response, data)

        return response.content, dict(response.headers), response.status_code

    async def post(
        self,
        path: str,
        *,
        params: Mapping[str, Any] | None = None,
        json: dict[str, Any] | None = None,
    ) -> dict[str, Any]:
        """Make a POST request.

        Args:
            path: API endpoint path.
            params: Query parameters.
            json: JSON body.

        Returns:
            Parsed JSON response.
        """
        return await self._request("POST", path, params=params, json=json)
