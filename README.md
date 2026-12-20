<p align="center">
  <img src="https://scrapebadger.com/logo-dark.png" alt="ScrapeBadger" width="400">
</p>

<h1 align="center">ScrapeBadger Python SDK</h1>

<p align="center">
  <a href="https://pypi.org/project/scrapebadger/"><img src="https://img.shields.io/pypi/v/scrapebadger.svg" alt="PyPI version"></a>
  <a href="https://pypi.org/project/scrapebadger/"><img src="https://img.shields.io/pypi/pyversions/scrapebadger.svg" alt="Python versions"></a>
  <a href="https://github.com/scrape-badger/scrapebadger-python/blob/main/LICENSE"><img src="https://img.shields.io/pypi/l/scrapebadger.svg" alt="License"></a>
  <a href="https://github.com/scrape-badger/scrapebadger-python/actions/workflows/test.yml"><img src="https://github.com/scrape-badger/scrapebadger-python/actions/workflows/test.yml/badge.svg" alt="Tests"></a>
  <a href="https://codecov.io/gh/scrape-badger/scrapebadger-python"><img src="https://codecov.io/gh/scrape-badger/scrapebadger-python/branch/main/graph/badge.svg" alt="Coverage"></a>
  <a href="https://github.com/astral-sh/ruff"><img src="https://img.shields.io/badge/code%20style-ruff-000000.svg" alt="Code style: ruff"></a>
  <a href="https://mypy-lang.org/"><img src="https://img.shields.io/badge/type%20checked-mypy-blue.svg" alt="Type checked: mypy"></a>
</p>

The official Python SDK for [ScrapeBadger](https://scrapebadger.com) - async web scraping APIs for Twitter, Google, Vinted, Reddit, and more.

## Features

- **Async-first** - Built with `asyncio` for high-performance concurrent scraping
- **Type-safe** - Full type hints and Pydantic models for all responses
- **Automatic pagination** - Iterator methods that follow cursors for you
- **Resilient retries** - Exponential backoff on transient errors
- **Async requests and webhooks** - Submit any slow call, poll or `wait` for it, or take a signed webhook; idempotency keys make re-submits safe
- **37+ Twitter endpoints** - Tweets, users, lists, communities, trends, geo, real-time streams
- **20 Google product APIs** - Search (with optional deferred AI Overview follow-up and free result link resolution), Maps, News, Hotels, Trends (incl. topic autocomplete), Jobs, Shopping (search + seller offers), Patents, Scholar (search + profiles + author + author citation + cite formats), Images, Videos, Finance, AI Mode, Lens, **Local Pack**, **Shorts**, **Flights**, Products, **Ads Transparency Center**
- **Vinted scraping** - Search items, item details, user profiles, brands, colors, markets
- **Reddit scraping** - Search posts/subreddits/users/domains, subreddit posts, post comments, user profiles, trophies, wiki pages, moderators
- **Web scraping** - Anti-bot bypass, JS rendering, screenshots, and selector/AI data extraction

## Installation

```bash
pip install scrapebadger
```

Or with [uv](https://github.com/astral-sh/uv):

```bash
uv add scrapebadger
```

## Quick Start

```python
import asyncio
from scrapebadger import ScrapeBadger

async def main():
    async with ScrapeBadger(api_key="your-api-key") as client:
        # Get a user profile
        user = await client.twitter.users.get_by_username("elonmusk")
        print(f"{user.name} has {user.followers_count:,} followers")

        # Scrape a website
        result = await client.web.scrape("https://scrapebadger.com", format="markdown")
        print(result.content)

        # Search tweets
        tweets = await client.twitter.tweets.search("python programming")
        for tweet in tweets.data:
            print(f"@{tweet.username}: {tweet.text[:100]}...")

asyncio.run(main())
```

## Authentication

Get your API key from [scrapebadger.com](https://scrapebadger.com/auth/signup?utm_source=python-sdk&utm_medium=referral) and pass it to the client:

```python
from scrapebadger import ScrapeBadger

client = ScrapeBadger(api_key="sb_live_xxxxxxxxxxxxx")
```

You can also set the `SCRAPEBADGER_API_KEY` environment variable:

```bash
export SCRAPEBADGER_API_KEY="sb_live_xxxxxxxxxxxxx"
```

## Dedicated ecommerce APIs

The `etsy`, `aliexpress`, `target`, `asos`, and `bestbuy` clients expose 44 dedicated ecommerce endpoints. These generated methods return response dictionaries; consult the endpoint documentation for response fields, supported filters, pagination and current pricing.

```python
async with ScrapeBadger(api_key="your-api-key") as client:
    etsy = await client.etsy.search_listings(query="ceramic mug")
    aliexpress = await client.aliexpress.search_products(query="wireless mouse")
    target = await client.target.search_products(query="coffee")
    asos = await client.asos.search_products(query="shoes", market="uk")
    bestbuy = await client.bestbuy.search_products(query="laptop")
```

| Client | Endpoints | Documentation |
|--------|-----------|---------------|
| `client.etsy` | 8 — listing search/detail/reviews, shop profile/listings/reviews, categories, autocomplete | [Etsy](https://docs.scrapebadger.com/etsy/overview) |
| `client.allegro` | 12 operations across Poland, Czechia, Slovakia and Hungary for offers, reviews, sellers and category browsing | [Allegro guide](docs/allegro.md) |
| `client.aliexpress` | 8 — product search/detail/reviews, store profile/products/categories, category navigation, autocomplete | [AliExpress](https://docs.scrapebadger.com/aliexpress/overview) |
| `client.target` | 11 — search, category browse/navigation, autocomplete, product detail/reviews/questions/availability, nearby stores/store detail, markets | [Target](https://docs.scrapebadger.com/target/overview) |
| `client.asos` | 7 — product search/detail, stock/prices, category navigation, search filters, autocomplete, markets | [ASOS](https://docs.scrapebadger.com/asos/overview) |
| `client.bestbuy` | 10 — search, category browse/navigation, deals, autocomplete, product detail/reviews/questions/availability, markets | [Best Buy](https://docs.scrapebadger.com/bestbuy/overview) |

Etsy and AliExpress category navigation is separate from search: their search methods do not offer a category filter. ASOS search follows its upstream semantic matching. Target and Best Buy serve the US market. The linked endpoint references describe further measured limits.

## Available APIs

| API | Description | Documentation |
|-----|-------------|---------------|
| **Web Scraping** | Scrape any website with JS rendering, anti-bot bypass, screenshots, and selector/AI extraction | [Web Scraping Guide](docs/web-scraping.md) |
| **Twitter** | 37+ endpoints for tweets, users, lists, communities, trends, and real-time streams | [Twitter Guide](docs/twitter.md) |
| **Google** | 20 products — Search, Maps, News, Hotels, Trends, Jobs, Shopping, Patents, Scholar, Images, Videos, Finance, AI Mode, Lens, Autocomplete, Local, Shorts, Flights, Products, Ads Transparency | [Google Guide](docs/google.md) |
| **Vinted** | Search items, item details, user profiles, brands, colors, statuses, and markets | [Vinted Guide](docs/vinted.md) |
| **Reddit** | Search posts, subreddits, users, and domains; fetch post comments, subreddit rules, moderators, wiki pages, user trophies | [Reddit Guide](docs/reddit.md) |
| **GitHub** | 2 endpoints — public user and organization profiles (overview with README and contributions, repositories, and user stars tabs) and public repository detail (identity, fork comparison, latest commit and checks, README, root files, languages, latest release, contributors, dependents, funding, community files). E.g. `client.github.get_repository("octocat", "Hello-World")` | [GitHub Docs](https://docs.scrapebadger.com/github/overview) |
| **Instagram** | User profile/about/related/posts/videos/reels/tagged/pinned/followers/following/stories/highlights, media detail/comments/replies/likers/oEmbed, search (users/hashtags/places/top/reels/music/autocomplete), hashtag/location/audio feeds | [Instagram Guide](docs/instagram.md) |
| **Amazon** | 14 endpoints — search, autocomplete, product detail, offers, reviews, bestsellers, new releases, deals, category browse, seller profile/products/feedback, markets, categories | [Amazon Guide](docs/amazon.md) |
| **eBay** | 13 endpoints across 18 markets — search, search by image (visual search), completed/sold search, item detail, item reviews, seller profile/items/feedback, category browse, categories, autocomplete, markets | [eBay Guide](docs/ebay.md) |
| **YouTube** | 39 endpoints — search, autocomplete, video detail/related/comments/replies/transcript/captions/streams/live-chat/batch, channel detail + videos/shorts/streams/playlists/community/about/subscriber-count/in-channel-search/resolve, playlists/items/mixes, trending/hashtag/home, shorts, community post/comments, music search, oembed, categories/languages/regions | [YouTube Guide](docs/youtube.md) |
| **TikTok** | 25 endpoints — user profile/videos/followers/following/liked/reposts, video detail/comments/replies/related/transcript/oEmbed, search (general/videos/hashtags/users), music detail/videos, hashtag detail/videos, trending videos/hashtags/songs, ad library, regions | [TikTok Guide](docs/tiktok.md) |
| **Immobiliare** | 8 endpoints across immobiliare.it, indomio.es, indomio.gr, immotop.lu — autocomplete, search, listing detail, agency profile/listings, price stats, markets, reference | [Immobiliare Guide](docs/immobiliare.md) |
| **LoopNet** | 5 endpoints across loopnet.com/.ca/.co.uk/.fr/.es — commercial-real-estate search (for-lease/for-sale/auctions), listing detail, broker profile, markets, property types | [LoopNet Guide](docs/loopnet.md) |
| **Apartments.com** | US rental listings with UNIT-LEVEL pricing — search by location with bed/price filters, plus per-unit rent, beds, baths, sqft and availability for every rentable unit | [Apartments Guide](docs/apartments.md) |
| **Wallapop** | 10 endpoints across Spain, Italy and Portugal — listing search with Wallapop's own filters (incl. cars: year, km, gearbox, horsepower), listing detail, user profile/listings/reviews, autocomplete, categories, search filters and filter options, markets | [Wallapop Docs](https://docs.scrapebadger.com/wallapop/overview) |
| **Walmart** | 11 endpoints (US-only) — search, category browse, deals feed, autocomplete, product detail, reviews, seller profile/products, store detail, markets | [Walmart Guide](docs/walmart.md) |
| **Gumtree** | 9 endpoints across UK, Australia and South Africa (`market="uk"` default, `"au"`, `"za"`) — search (category, location/postcode radius, price, seller type, urgent/photos, category-specific filters), search filters with live counts, listing detail (full vehicle spec, seller rating/verification, masked phone), seller listings, keyword and location autocomplete, location and category trees, markets. E.g. `client.gumtree.search(market="au", category="18320", location="3003435", distance=10)` or `client.gumtree.search(market="za", category="9077", location="3100003")` | [Gumtree Docs](https://docs.scrapebadger.com/gumtree/overview) |
| **AutoScout24** | 4 endpoints — search, listing detail (URL or UUID), filters, markets | [AutoScout24 Docs](https://docs.scrapebadger.com/autoscout24/overview) |
| **Yelp** | 2 endpoints — business search (location, query, category alias, sort, price, 8 feature refinements, pages 1–11, ads separate) and markets (us, ca). E.g. `client.yelp.search_businesses(location="San Francisco, CA", query="pizza")` | [Yelp Docs](https://docs.scrapebadger.com/yelp/overview) |
| **Baidu** | 4 endpoints — web search (language + date filters), news vertical, image search, autocomplete. Results carry the **real target URL**, not just Baidu's tracking redirect; web search also lists Baidu's own cards (Baike, AI answer, images ...) in `cards` | [Baidu Docs](https://docs.scrapebadger.com/baidu/overview) |
| **Bing** | 6 endpoints — web search (with ads + related searches), image search, video search, news vertical, autocomplete, markets | [Bing Docs](https://docs.scrapebadger.com/bing/overview) |
| **DuckDuckGo** | 7 endpoints — web search (with abstract box), image/news/video search, autocomplete, instant answers, regions | [DuckDuckGo Docs](https://docs.scrapebadger.com/duckduckgo/overview) |
| **Yahoo** | 6 endpoints across 35 markets — web search (with ads + related searches), image search, video search, news vertical, autocomplete, markets | [Yahoo Docs](https://docs.scrapebadger.com/yahoo/overview) |
| **Yandex** | 4 endpoints across 6 markets (tr/com/ru/by/kz/uz) — web search (organic + ads + sitelinks + inline media), image search, reverse-image (CBIR) search, markets | [Yandex Docs](https://docs.scrapebadger.com/yandex/overview) |
| **Naver** | 55 endpoints — integrated & vertical search (news, blog, cafe, kin, image, video, clip, web), autocomplete, local & Place detail/reviews/photos, Shopping rankings/insight/finder & catalog search/price comparison, SmartStore & Brand stores, commerce products with reviews & Q&A, and Shopping Live | [Naver Docs](https://docs.scrapebadger.com/naver/overview) |
| **Trustpilot** | 6 endpoints — business profile (TrustScore, star distribution, AI summary), reviews with Trustpilot's filters (stars, language, date, verified, replies, search, topics), single review, business search, category tree, category rankings. E.g. `client.trustpilot.get_business_reviews("www.amazon.com", stars="1,2")` | [Trustpilot Docs](https://docs.scrapebadger.com/trustpilot/overview) |
| **ChatGPT** | Prompt the real chatgpt.com anonymously — structured answer with citations anchored to character offsets, the full retrieved search trail, and AEO/GEO brand-visibility analysis | [ChatGPT Guide](docs/chatgpt.md) |
| **Gemini** | Prompt the real gemini.google.com anonymously — structured answer with cited web sources, the full retrieved search trail, and AEO/GEO brand-visibility analysis | [Gemini Docs](https://docs.scrapebadger.com/gemini/overview) |

## Quotes and feedback

These calls are free and never billed.

```python
async with ScrapeBadger(api_key="your-api-key") as client:
    # What would a call cost, are its params valid, how long does it take?
    quote = await client.agent.quote("GET", "/v1/google/search", params={"q": "coffee"})
    print(quote.valid, quote.errors, quote.credits.max, quote.usd, quote.latency)

    # Report a bug or send feedback (pass the failing call's X-Request-ID).
    await client.agent.report_bug("Empty results for a valid query", request_id=request_id)
    await client.agent.feedback("Need a Google Maps photos endpoint")
```

ScrapeBadger does not cache or store responses: every call is fetched fresh and billed, and `results.get` (the old free re-read) is deprecated because `GET /v1/results/{id}` was removed on 2026-11-09. To reshape a result, re-run the call with the `jq`, `fields` or `max_items` view parameters.

For an agent trial key, `await client.account.get_account_info()` carries an `agent_trial` block; parse it with `AgentTrial.model_validate(info["agent_trial"])` for `credits_remaining`, `expires_at` and `claim_url`.

## Async requests and webhooks

Slow calls can run asynchronously: AI asks such as ChatGPT or Gemini take 15–40 s, sometimes over a minute. `client.requests.submit` sends any `/v1` call with `Prefer: respond-async`. You get a `request_id` at once and the result later, by polling (free) or by a signed webhook. The call is billed once, when it completes; a call that never completes is not billed. Results are kept for about 15 minutes.

```python
from scrapebadger import ScrapeBadger

async with ScrapeBadger(api_key="your-api-key") as client:
    req = await client.requests.submit(
        "/v1/chatgpt/ask",
        params={"prompt": "best crm for startups", "country": "us"},
        callback_url="https://example.com/hooks/scrapebadger",
        idempotency_key="crm-question-42",  # a re-submit with this key never runs or bills twice
    )
    print(req.request_id, req.status)  # "running": the result goes to the callback URL

    # Or, without a webhook, wait for it here (polls are free and honour Retry-After):
    done = await client.requests.wait(req.request_id, timeout=300)
    print(done.status_code, done.body["answer"])
```

- `submit(path, *, method="GET", params=None, json=None, callback_url=None, wait=None, idempotency_key=None)` returns an `AsyncRequest`. That is `status="running"` with `request_id` and `retry_after_seconds`, or `status="completed"` with `status_code`, `headers` and `body` when the call finished within `wait` seconds (0–120). `wait` defaults to 0 with a `callback_url` (answer at once), otherwise to the API's default (25 s).
- `idempotency_key` (1–200 visible ASCII characters) makes a re-submit safe. The same call with the same key within 15 minutes returns the first call's state with `replayed=True` instead of running it again. The same key with a different call raises `ScrapeBadgerError` 409 `idempotency_key_reused`. The SDK retries a submit whose answer was lost in transit only when it has a key.
- `requests.get(request_id)` polls once. `requests.wait(request_id, timeout=600)` polls until the call is done and raises `AsyncRequestTimeoutError` (also a `TimeoutError`) if it is still running. The call keeps running either way: poll again, never re-submit. A finished call with an error status is raised as the matching exception (for example `ServerError` for a 502), as for a synchronous call.
- `requests.callback_status(request_id)` reports the webhook delivery: `state` (`pending`, `delivering`, `delivered` or `failed`), `attempts`, `last_status`, `last_error`, `next_attempt_at` and `delivered_at`. `account.webhook_deliveries(limit=50)` lists the account's deliveries of the last 24 hours.
- `requests.batch([...], callback_url=...)` submits up to 100 GET reads in one call.

### Receive the webhook

When the call completes, ScrapeBadger POSTs a `request.completed` event to the callback URL. It is signed with your account's secret: `(await client.account.webhook_secret()).secret`. Rotate it with `account.rotate_webhook_secret()`; both need a full-access key.

- Verify the signature on the **raw** body before you trust it, and reject stale deliveries with `sent_at`.
- Answer with a `2xx` within 10 s, and do slow work afterwards.
- Failed deliveries are retried after 10 s, 60 s and 5 min, so deduplicate on `request_id`.

```python
import os

from fastapi import FastAPI, HTTPException, Request
from scrapebadger.webhooks import parse_event, verify_signature

app = FastAPI()
SECRET = os.environ["SCRAPEBADGER_WEBHOOK_SECRET"]
seen: set[str] = set()  # use your database in production


@app.post("/hooks/scrapebadger")
async def scrapebadger_hook(request: Request) -> dict[str, bool]:
    raw = await request.body()  # the raw bytes, before any JSON parsing
    try:
        event = parse_event(raw)
    except ValueError:
        raise HTTPException(400) from None
    signature = request.headers.get("X-ScrapeBadger-Signature", "")
    if not verify_signature(SECRET, raw, signature, sent_at=event.sent_at):
        raise HTTPException(401)
    if event.request_id not in seen:
        seen.add(event.request_id)
        # event.status and event.body are the call's own, errors included. A body over
        # 1 MB is left out (event.body_omitted): fetch it from event.result_url.
        print(event.status, event.body)
    return {"ok": True}
```

`verify_signature(secret, raw_body, signature, *, sent_at=None, tolerance_s=300)` compares in constant time and never raises. It returns `False` for a wrong, missing or malformed signature, or for a `sent_at` more than `tolerance_s` seconds away. Pass the `sent_at` from the parsed body: the body is what is signed. `parse_event(raw_body)` returns a `WebhookEvent` with `event`, `request_id`, `batch_id`, `status`, `headers`, `body`, `body_omitted`, `body_size`, `result_url`, `result_expires_at`, `attempt` and `sent_at`. It raises `ValueError` for a body that is not such an event.

See [Async requests and webhooks](https://docs.scrapebadger.com/long-running-requests) in the docs.

## Error Handling

```python
from scrapebadger import (
    ScrapeBadger,
    ScrapeBadgerError,
    AuthenticationError,
    RateLimitError,
    InsufficientCreditsError,
    NotFoundError,
    ValidationError,
    DedicatedAPIRequiredError,
    ServerError,
)

async with ScrapeBadger(api_key="your-key") as client:
    try:
        user = await client.twitter.users.get_by_username("elonmusk")
    except AuthenticationError:
        print("Invalid API key")
    except RateLimitError as e:
        print(f"Too many concurrent requests. Retry after {e.retry_after} seconds")
        print(f"Running: {e.concurrent_requests} of {e.max_concurrency}")
    except InsufficientCreditsError:
        print("Out of credits! Purchase more at scrapebadger.com")
    except NotFoundError:
        print("User not found")
    except ValidationError as e:
        print(f"Invalid parameters: {e}")
    except DedicatedAPIRequiredError as e:
        # client.web.scrape() on an X, TikTok or Instagram page: use that API
        print(f"Use the {e.dedicated_api} API: {e.docs_url}")
    except ServerError:
        print("Server error, try again later")
    except ScrapeBadgerError as e:
        print(f"API error: {e}")
```

## Configuration

### Custom Timeout and Retries

```python
from scrapebadger import ScrapeBadger

client = ScrapeBadger(
    api_key="your-key",
    timeout=120.0,      # Request timeout in seconds (default: 300)
    max_retries=5,      # Retry attempts (default: 10)
)
```

### Advanced Configuration

```python
from scrapebadger import ScrapeBadger
from scrapebadger._internal import ClientConfig

config = ClientConfig(
    api_key="your-key",
    base_url="https://scrapebadger.com",
    timeout=300.0,
    connect_timeout=10.0,
    max_retries=10,
    retry_on_status=(500, 502, 503, 504),
    headers={"X-Custom-Header": "value"},
)

client = ScrapeBadger(config=config)
```

### Retry Behavior

The SDK automatically retries requests that fail with 500, 502, 503, or 504 status
codes, as well as transport-level failures (timeouts, network errors, dropped
connections), using exponential backoff (1s, 2s, 4s, 8s, ...). Retryable HTTP
responses with a valid `Retry-After` header wait at least that long, whether
given as seconds or an HTTP-date, without shortening exponential backoff.
Missing or invalid headers keep the backoff, and `max_retries` still limits
retry attempts. Each retry logs a warning:

```
⚠ 503 Service Unavailable — retrying in 4s (attempt 3/10)
```

To see these warnings, configure Python logging:

```python
import logging
logging.basicConfig(level=logging.WARNING)
```

### Concurrency

Every ScrapeBadger account has a **max concurrency**: how many requests it can
have running at the same time, across all of its API keys. There is no
per-minute limit; send as many requests as you like, as long as no more than
`max_concurrency` are in flight at once. Your plan sets the number, see
[pricing](https://scrapebadger.com/pricing).

Check it with the account endpoint (free):

```python
info = await client.account.get_account_info()
print(info["max_concurrency"])      # requests the account may run at once
print(info["concurrent_requests"])  # running right now, not counting this call
```

To stay under it, cap your own in-flight calls, for example with a semaphore:

```python
import asyncio

from scrapebadger import ScrapeBadger

async with ScrapeBadger(api_key="your-key") as client:
    info = await client.account.get_account_info()
    slots = asyncio.Semaphore(info["max_concurrency"])

    async def fetch(username: str):
        async with slots:
            return await client.twitter.users.get_by_username(username)

    users = await asyncio.gather(*(fetch(u) for u in ["elonmusk", "nasa", "github"]))
```

The limit counts every request of the account, whichever key, process or
machine sends it, so split the number between workers that share an account.
The `*_all` iterators fetch one page at a time and hold one slot. An async
request (`client.requests.submit`) holds its slot until the call finishes;
polling it does not take one.

A request over the limit is refused before it runs, so it is not charged. The
API answers `429` with `Retry-After: 1`:

```json
{
  "error": "concurrency_limit_exceeded",
  "detail": "Too many concurrent requests: ...",
  "max_concurrency": 5,
  "concurrent_requests": 5
}
```

The SDK retries this 429 by itself: it waits `Retry-After`, then 2, 4, 8 and at
most 10 seconds between attempts, up to `max_retries` (10 by default). Only when
the retries run out does it raise `RateLimitError`, with `max_concurrency`,
`concurrent_requests` and `retry_after` (seconds). Capping your own in-flight
calls as above avoids the wait altogether.

Successful responses carry `X-Concurrency-Limit` (your max concurrency) and
`X-Concurrency-Remaining` (free slots once this request started).

## Development

### Setup

```bash
# Clone the repository
git clone https://github.com/scrape-badger/scrapebadger-python.git
cd scrapebadger-python

# Install dependencies with uv
uv sync --dev

# Install pre-commit hooks
uv run pre-commit install
```

### Running Tests

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=src/scrapebadger --cov-report=html

# Run specific tests
uv run pytest tests/test_client.py -v
```

### Code Quality

```bash
# Lint
uv run ruff check src/ tests/

# Format
uv run ruff format src/ tests/

# Type check
uv run mypy src/

# All checks
uv run ruff check src/ tests/ && uv run ruff format --check src/ tests/ && uv run mypy src/
```

## Contributing

Contributions are welcome! Please read our [Contributing Guide](CONTRIBUTING.md) for details.

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Make your changes
4. Run tests and linting (`uv run pytest && uv run ruff check`)
5. Commit your changes (`git commit -m 'Add amazing feature'`)
6. Push to the branch (`git push origin feature/amazing-feature`)
7. Open a Pull Request

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

- **Documentation**: [docs.scrapebadger.com](https://docs.scrapebadger.com)
- **Issues**: [GitHub Issues](https://github.com/scrape-badger/scrapebadger-python/issues)
- **Email**: support@scrapebadger.com
- **Discord**: [Join our community](https://discord.com/invite/3WvwTyWVCx)

---

Made with ❤️ by [ScrapeBadger](https://scrapebadger.com)

### Verified public Facebook Marketplace

```python
page = await client.facebook.search_marketplace(
    query="bicycle", location="london", radius="20", days_since_listed="2",
    sort_by="creation_time_descend", strict_filters=True, include_details=True,
)
```

No Facebook account is needed. Radius is verified in kilometres against approximate
listing coordinates. Follow the opaque `end_cursor` with unchanged filters, even
after an empty filtered page. Continuations explore price ranges (up to eight pages,
one-hour cursor expiry); coverage and discovery freshness are partial. Sort all
collected pages by `creation_time_utc` and persist IDs for daily deduplication.
See the [daily collector](https://github.com/scrape-badger/scrapebadger/blob/main/examples/facebook_marketplace_monitor.py).
