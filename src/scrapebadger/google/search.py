"""Google Web Search (SERP) client."""

from __future__ import annotations

import asyncio
from time import monotonic
from typing import TYPE_CHECKING, Any, Literal, overload

if TYPE_CHECKING:
    from scrapebadger._internal.client import BaseClient

# POST /v1/google/resolve takes 1 to 25 rows per request.
_RESOLVE_MAX_ROWS = 25
# resolve_all() waits at least this long between two rounds of requests.
_RESOLVE_MIN_WAIT_S = 1.0


def _is_waiting(row: dict[str, Any]) -> bool:
    """True when a row has a ``link_token`` to send and has not failed."""
    return bool(row.get("link_token")) and row.get("error") is None


class SearchClient:
    """Client for Google Web Search.

    Example:
        ```python
        serp = await client.google.search.search("python 3.13")
        for result in serp["organic_results"]:
            print(result["title"], result["link"])

        # Some links are still Google redirects: get the real URLs (free).
        results = await client.google.search.resolve_all(serp["organic_results"])
        ```
    """

    def __init__(self, client: BaseClient) -> None:
        self._client = client

    @overload
    async def search(
        self,
        q: str,
        *,
        gl: str = "us",
        hl: str = "en",
        num: int = 10,
        start: int = 0,
        domain: str = "google.com",
        device: str = "desktop",
        location: str | None = None,
        lr: str | None = None,
        tbs: str | None = None,
        safe: str = "off",
        uule: str | None = None,
        filter: int | None = None,
        nfpr: int = 0,
        cr: str | None = None,
        ludocid: str | None = None,
        lsig: str | None = None,
        kgmid: str | None = None,
        si: str | None = None,
        ibp: str | None = None,
        uds: str | None = None,
        ai_overview: bool = False,
        expand_related_questions: bool | int | None = None,
        include_ads: bool = False,
        mode: Literal["full", "fast"] = "full",
        google_domain: str | None = None,
        lat: float | None = None,
        lon: float | None = None,
        radius: float | None = None,
        color_scheme: Literal["light", "dark"] | None = None,
        tbm: Literal["isch", "lcl", "vid", "nws", "shop", "pts", "bks"] | None = None,
        udm: str | None = None,
        no_cache: bool = False,
        as_dt: str | None = None,
        as_epq: str | None = None,
        as_eq: str | None = None,
        as_lq: str | None = None,
        as_nlo: str | None = None,
        as_nhi: str | None = None,
        as_oq: str | None = None,
        as_q: str | None = None,
        as_qdr: str | None = None,
        as_rq: str | None = None,
        as_sitesearch: str | None = None,
        oq: str | None = None,
        sourceid: str | None = None,
        ie: str | None = None,
        user_agent: str | None = None,
        require_resolved_links: bool = False,
        pages: Literal[1] = 1,
        output: Literal["html"],
    ) -> str: ...

    @overload
    async def search(
        self,
        q: str,
        *,
        gl: str = "us",
        hl: str = "en",
        num: int = 10,
        start: int = 0,
        domain: str = "google.com",
        device: str = "desktop",
        location: str | None = None,
        lr: str | None = None,
        tbs: str | None = None,
        safe: str = "off",
        uule: str | None = None,
        filter: int | None = None,
        nfpr: int = 0,
        cr: str | None = None,
        ludocid: str | None = None,
        lsig: str | None = None,
        kgmid: str | None = None,
        si: str | None = None,
        ibp: str | None = None,
        uds: str | None = None,
        ai_overview: bool = False,
        expand_related_questions: bool | int | None = None,
        include_ads: bool = False,
        mode: Literal["full", "fast"] = "full",
        google_domain: str | None = None,
        lat: float | None = None,
        lon: float | None = None,
        radius: float | None = None,
        color_scheme: Literal["light", "dark"] | None = None,
        tbm: Literal["isch", "lcl", "vid", "nws", "shop", "pts", "bks"] | None = None,
        udm: str | None = None,
        no_cache: bool = False,
        as_dt: str | None = None,
        as_epq: str | None = None,
        as_eq: str | None = None,
        as_lq: str | None = None,
        as_nlo: str | None = None,
        as_nhi: str | None = None,
        as_oq: str | None = None,
        as_q: str | None = None,
        as_qdr: str | None = None,
        as_rq: str | None = None,
        as_sitesearch: str | None = None,
        oq: str | None = None,
        sourceid: str | None = None,
        ie: str | None = None,
        user_agent: str | None = None,
        require_resolved_links: bool = False,
        pages: Literal[1] = 1,
        output: Literal["json"] = "json",
    ) -> dict[str, Any]: ...

    @overload
    async def search(
        self,
        q: str,
        *,
        gl: str = "us",
        hl: str = "en",
        num: int = 10,
        start: int = 0,
        domain: str = "google.com",
        device: str = "desktop",
        location: str | None = None,
        lr: str | None = None,
        tbs: str | None = None,
        safe: str = "off",
        uule: str | None = None,
        filter: int | None = None,
        nfpr: int = 0,
        cr: str | None = None,
        ludocid: str | None = None,
        lsig: str | None = None,
        kgmid: str | None = None,
        si: str | None = None,
        ibp: str | None = None,
        uds: str | None = None,
        ai_overview: bool = False,
        expand_related_questions: bool | int | None = None,
        include_ads: bool = False,
        mode: Literal["full", "fast"] = "full",
        google_domain: str | None = None,
        lat: float | None = None,
        lon: float | None = None,
        radius: float | None = None,
        color_scheme: Literal["light", "dark"] | None = None,
        tbm: Literal["isch", "lcl", "vid", "nws", "shop", "pts", "bks"] | None = None,
        udm: str | None = None,
        no_cache: bool = False,
        as_dt: str | None = None,
        as_epq: str | None = None,
        as_eq: str | None = None,
        as_lq: str | None = None,
        as_nlo: str | None = None,
        as_nhi: str | None = None,
        as_oq: str | None = None,
        as_q: str | None = None,
        as_qdr: str | None = None,
        as_rq: str | None = None,
        as_sitesearch: str | None = None,
        oq: str | None = None,
        sourceid: str | None = None,
        ie: str | None = None,
        user_agent: str | None = None,
        require_resolved_links: bool = False,
        pages: int = 1,
        output: Literal["json", "html"],
    ) -> dict[str, Any] | str: ...

    async def search(
        self,
        q: str,
        *,
        gl: str = "us",
        hl: str = "en",
        num: int = 10,
        start: int = 0,
        domain: str = "google.com",
        device: str = "desktop",
        location: str | None = None,
        lr: str | None = None,
        tbs: str | None = None,
        safe: str = "off",
        uule: str | None = None,
        filter: int | None = None,
        nfpr: int = 0,
        cr: str | None = None,
        ludocid: str | None = None,
        lsig: str | None = None,
        kgmid: str | None = None,
        si: str | None = None,
        ibp: str | None = None,
        uds: str | None = None,
        ai_overview: bool = False,
        expand_related_questions: bool | int | None = None,
        include_ads: bool = False,
        mode: Literal["full", "fast"] = "full",
        google_domain: str | None = None,
        lat: float | None = None,
        lon: float | None = None,
        radius: float | None = None,
        color_scheme: Literal["light", "dark"] | None = None,
        tbm: Literal["isch", "lcl", "vid", "nws", "shop", "pts", "bks"] | None = None,
        udm: str | None = None,
        no_cache: bool = False,
        as_dt: str | None = None,
        as_epq: str | None = None,
        as_eq: str | None = None,
        as_lq: str | None = None,
        as_nlo: str | None = None,
        as_nhi: str | None = None,
        as_oq: str | None = None,
        as_q: str | None = None,
        as_qdr: str | None = None,
        as_rq: str | None = None,
        as_sitesearch: str | None = None,
        oq: str | None = None,
        sourceid: str | None = None,
        ie: str | None = None,
        user_agent: str | None = None,
        require_resolved_links: bool = False,
        pages: int = 1,
        output: Literal["json", "html"] = "json",
    ) -> dict[str, Any] | str:
        """Search Google and get a structured SERP response.

        Args:
            google_domain: Alias for domain; Google requests use google.com with country targeting.
            lat: Latitude; supply together with lon instead of location or uule.
            lon: Longitude; supply together with lat.
            radius: Accuracy in meters; needs lat/lon or a city with a known center.
            color_scheme: Google color scheme.
            tbm: Search type; use output=html or the dedicated vertical APIs.
            udm: Google result filter: 14 web, 18 forums. Other verticals require output=html.
            no_cache: No effect: ScrapeBadger no longer caches responses, so
                every call is a fresh Google fetch. Kept for compatibility.
            as_dt: Site restriction mode: i includes, e excludes as_sitesearch.
            as_epq: Exact phrase.
            as_eq: Words to exclude.
            as_lq: Find pages linking to this URL; availability depends on Google.
            as_nlo: Numeric range minimum.
            as_nhi: Numeric range maximum.
            as_oq: Match any of these words.
            as_q: Additional query words.
            as_qdr: Time range, such as d, w, m or y1.
            as_rq: Related URL; availability depends on Google.
            as_sitesearch: Restrict results to a site.
            oq: Original query sent to Google. Defaults to q; an empty string omits it.
            sourceid: Google source identifier. Defaults to chrome; an empty string omits it.
            ie: Google input encoding hint. Defaults to UTF-8; an empty string omits it.
            user_agent: Custom User-Agent override.
            require_resolved_links: Return only when every organic result has its
                own URL: Google redirect links are resolved before the answer is
                sent. JSON only. The API returns 503 (not billed) when they cannot
                all be resolved in time; retry, or leave it off and use
                :meth:`resolve_all` afterwards.
            pages: Result pages (1-3) to fetch together, from ``start``. More
                than 1 needs ``output="html"`` and returns a dict whose ``pages``
                list holds each page's ``html``. Each page is billed as one
                Search request.
            output: json returns structured results; html returns the raw page.
            q: Search query (supports Google operators like `site:`, `intitle:`).
            gl: Country code (default "us").
            hl: Language code (default "en").
            num: Results per page (1-100).
            start: Page offset (0, 10, 20, ...).
            domain: Google domain (e.g. "google.com", "google.co.uk").
            device: "desktop" or "mobile".
            location: City-level geo-targeting.
            lr: Language restrict (e.g. "lang_en").
            tbs: Time filter (e.g. "qdr:d" for past 24h).
            safe: Safe search ("off", "medium", "high").
            uule: UULE encoded location.
            filter: Show omitted results when set to 0.
            nfpr: Set to 1 to disable auto-correction.
            cr: Country restrict.
            ludocid: Google Place CID.
            lsig: Knowledge Graph map ID.
            kgmid: Knowledge Graph entity ID.
            si: Cached search params token.
            ibp: Layout control.
            uds: Google filter string.
            ai_overview: When True, chase Google's deferred AI Overview
                page_token with a follow-up fetch and merge the result back
                into `ai_overview`. Adds ~1s when the SERP actually defers
                the overview; no-op otherwise. Credit cost is configured
                per-endpoint by ScrapeBadger admins — query the public
                ``/public/pricing`` API for the live rate.
            expand_related_questions: Open the People Also Ask questions
                and return their answers. ``True`` opens every question the
                page shows (usually four), an integer ``N`` opens the first
                N (0-99; ``0`` or ``False`` opens none). Each answered
                question in ``related_questions`` then carries
                ``text_blocks`` and ``references``, in the same shape as
                ``ai_overview``. The answers are fetched on the same session
                that served the SERP, so there is no way to expand a
                question later; a question whose answer did not come back
                keeps them ``None``. Each answered question bills as one
                more Search request (credits = 20 x (1 + answered) at
                today's price); a question that does not come back is not
                billed. Adds about a second per question. Upgrades
                ``mode="fast"`` to ``"full"``. Not accepted by
                ``/v1/google/light/search``.
            include_ads: When True and the results page has no text ads, read
                them from Google's ad preview for the same search, country
                and location. ``search_metadata.ads_status`` then says
                ``"present"``, ``"absent"`` (Google sent the preview and it
                had no ads) or ``"unavailable"`` (a retry may return them).
                Those ads' ``link`` is the advertiser's website. First page
                of JSON results only. Adds a few seconds when the preview is
                needed. Upgrades ``mode="fast"`` to ``"full"``.
            mode: ``"full"`` (default) returns the complete SERP with every
                block — organic, ads, knowledge graph, People Also Ask, AI
                Overview, local pack, news, related searches, videos.
                ``"fast"`` (~30-50% faster cold) hits Google's lite
                ``gbv=1`` endpoint and returns only organic results +
                related searches. Rich blocks (KG, local, AI Overview, news)
                are not returned. Auto-upgrades to ``"full"`` when
                ``ai_overview=True`` or ``expand_related_questions`` is set.
                ``"fast"`` has a 12-second processing budget; past it the
                API returns ``503`` with ``Retry-After: 60``.

        A full-mode query with a ``site:`` operator is answered from
        Google's Web tab: ``organic_results``, ``related_searches`` and
        ``pagination`` only, rich blocks empty (pass ``ai_overview=True``
        for the full page). When Google explicitly finds nothing,
        ``organic_results`` is empty and
        ``search_information.organic_results_state`` is ``"no_results"``;
        when it drops quotes to find results, it is
        ``"Results for relaxed query"``.

        Returns:
            Structured SERP response containing:
            - `search_information`: total_results, time_taken, query_displayed,
              organic_results_state
            - `organic_results`: position/title/link/snippet/displayed_link,
              plus `date`, `sitelinks`, `rich_snippet` and `read_more_link`
              when Google shows them. A result whose `link` is still a
              Google redirect also has `link_token` and
              `retry_after_seconds` (0 = can be resolved right away); both
              are ``None`` when `link` is already the real URL. Pass the
              results to :meth:`resolve_all` to get the real URLs.
            - `ads`, `knowledge_graph`, `related_searches`,
              `people_also_search_for`
            - `related_questions`: question, rank, `type` (``"ai_overview"``
              or ``None``), and `text_blocks` / `references` when expanded
            - `ai_overview`: `text_blocks` (paragraph, heading and list
              blocks; list blocks carry `list_items`) with
              `reference_indexes` (0-based into `references`), and
              `references` (title, link, source, domain, snippet, logo,
              and `link_token` / `retry_after_seconds` while `link` is a
              Google redirect: pass the list to :meth:`resolve_all`)
            - `shopping_results`: position, category, title, price,
              extracted_price, original_price, extracted_original_price,
              source, rating, reviews, delivery, extensions, thumbnail,
              product_id, catalog_id, product_link,
              scrapebadger_product_detail_link
            - `perspectives`, `discussions_and_forums`, `short_videos`,
              `things_to_know`
            - `local_results`, `inline_videos`
            - `pagination`
        """
        params: dict[str, Any] = {
            "google_domain": google_domain,
            "lat": lat,
            "lon": lon,
            "radius": radius,
            "color_scheme": color_scheme,
            "tbm": tbm,
            "udm": udm,
            "no_cache": no_cache,
            "as_dt": as_dt,
            "as_epq": as_epq,
            "as_eq": as_eq,
            "as_lq": as_lq,
            "as_nlo": as_nlo,
            "as_nhi": as_nhi,
            "as_oq": as_oq,
            "as_q": as_q,
            "as_qdr": as_qdr,
            "as_rq": as_rq,
            "as_sitesearch": as_sitesearch,
            "oq": oq,
            "sourceid": sourceid,
            "ie": ie,
            "user_agent": user_agent,
            "output": output,
            "q": q,
            "gl": gl,
            "hl": hl,
            "num": num,
            "start": start,
            "domain": domain,
            "device": device,
            "location": location,
            "lr": lr,
            "tbs": tbs,
            "safe": safe,
            "uule": uule,
            "filter": filter,
            "nfpr": nfpr,
            "cr": cr,
            "ludocid": ludocid,
            "lsig": lsig,
            "kgmid": kgmid,
            "si": si,
            "ibp": ibp,
            "uds": uds,
        }
        if ai_overview:
            params["ai_overview"] = True
        if expand_related_questions is True:
            params["expand_related_questions"] = "true"
        elif expand_related_questions:  # an int N; None, False and 0 open none
            if not 0 < expand_related_questions <= 99:
                raise ValueError("expand_related_questions must be True or an integer 0-99")
            params["expand_related_questions"] = expand_related_questions
        if include_ads:
            params["include_ads"] = True
        if mode != "full":
            params["mode"] = mode
        if require_resolved_links:
            params["require_resolved_links"] = True
        if pages != 1:
            params["pages"] = pages
        elif output == "html":
            body, _, _ = await self._client.get_raw("/v1/google/search", params=params)
            return body.decode("utf-8")
        return await self._client.get("/v1/google/search", params=params)

    @overload
    async def light(
        self,
        q: str,
        *,
        gl: str = "us",
        hl: str = "en",
        num: int = 10,
        start: int = 0,
        domain: str = "google.com",
        location: str | None = None,
        safe: str = "off",
        device: str | None = None,
        lr: str | None = None,
        tbs: str | None = None,
        uule: str | None = None,
        filter: int | None = None,
        nfpr: int | None = None,
        cr: str | None = None,
        ludocid: str | None = None,
        lsig: str | None = None,
        kgmid: str | None = None,
        si: str | None = None,
        ibp: str | None = None,
        uds: str | None = None,
        google_domain: str | None = None,
        lat: float | None = None,
        lon: float | None = None,
        radius: float | None = None,
        color_scheme: Literal["light", "dark"] | None = None,
        tbm: Literal["isch", "lcl", "vid", "nws", "shop", "pts", "bks"] | None = None,
        udm: str | None = None,
        no_cache: bool = False,
        as_dt: str | None = None,
        as_epq: str | None = None,
        as_eq: str | None = None,
        as_lq: str | None = None,
        as_nlo: str | None = None,
        as_nhi: str | None = None,
        as_oq: str | None = None,
        as_q: str | None = None,
        as_qdr: str | None = None,
        as_rq: str | None = None,
        as_sitesearch: str | None = None,
        oq: str | None = None,
        sourceid: str | None = None,
        ie: str | None = None,
        user_agent: str | None = None,
        require_resolved_links: bool = False,
        output: Literal["html"],
    ) -> str: ...

    @overload
    async def light(
        self,
        q: str,
        *,
        gl: str = "us",
        hl: str = "en",
        num: int = 10,
        start: int = 0,
        domain: str = "google.com",
        location: str | None = None,
        safe: str = "off",
        device: str | None = None,
        lr: str | None = None,
        tbs: str | None = None,
        uule: str | None = None,
        filter: int | None = None,
        nfpr: int | None = None,
        cr: str | None = None,
        ludocid: str | None = None,
        lsig: str | None = None,
        kgmid: str | None = None,
        si: str | None = None,
        ibp: str | None = None,
        uds: str | None = None,
        google_domain: str | None = None,
        lat: float | None = None,
        lon: float | None = None,
        radius: float | None = None,
        color_scheme: Literal["light", "dark"] | None = None,
        tbm: Literal["isch", "lcl", "vid", "nws", "shop", "pts", "bks"] | None = None,
        udm: str | None = None,
        no_cache: bool = False,
        as_dt: str | None = None,
        as_epq: str | None = None,
        as_eq: str | None = None,
        as_lq: str | None = None,
        as_nlo: str | None = None,
        as_nhi: str | None = None,
        as_oq: str | None = None,
        as_q: str | None = None,
        as_qdr: str | None = None,
        as_rq: str | None = None,
        as_sitesearch: str | None = None,
        oq: str | None = None,
        sourceid: str | None = None,
        ie: str | None = None,
        user_agent: str | None = None,
        require_resolved_links: bool = False,
        output: Literal["json"] = "json",
    ) -> dict[str, Any]: ...

    @overload
    async def light(
        self,
        q: str,
        *,
        gl: str = "us",
        hl: str = "en",
        num: int = 10,
        start: int = 0,
        domain: str = "google.com",
        location: str | None = None,
        safe: str = "off",
        device: str | None = None,
        lr: str | None = None,
        tbs: str | None = None,
        uule: str | None = None,
        filter: int | None = None,
        nfpr: int | None = None,
        cr: str | None = None,
        ludocid: str | None = None,
        lsig: str | None = None,
        kgmid: str | None = None,
        si: str | None = None,
        ibp: str | None = None,
        uds: str | None = None,
        google_domain: str | None = None,
        lat: float | None = None,
        lon: float | None = None,
        radius: float | None = None,
        color_scheme: Literal["light", "dark"] | None = None,
        tbm: Literal["isch", "lcl", "vid", "nws", "shop", "pts", "bks"] | None = None,
        udm: str | None = None,
        no_cache: bool = False,
        as_dt: str | None = None,
        as_epq: str | None = None,
        as_eq: str | None = None,
        as_lq: str | None = None,
        as_nlo: str | None = None,
        as_nhi: str | None = None,
        as_oq: str | None = None,
        as_q: str | None = None,
        as_qdr: str | None = None,
        as_rq: str | None = None,
        as_sitesearch: str | None = None,
        oq: str | None = None,
        sourceid: str | None = None,
        ie: str | None = None,
        user_agent: str | None = None,
        require_resolved_links: bool = False,
        output: Literal["json", "html"],
    ) -> dict[str, Any] | str: ...

    async def light(
        self,
        q: str,
        *,
        gl: str = "us",
        hl: str = "en",
        num: int = 10,
        start: int = 0,
        domain: str = "google.com",
        location: str | None = None,
        safe: str = "off",
        device: str | None = None,
        lr: str | None = None,
        tbs: str | None = None,
        uule: str | None = None,
        filter: int | None = None,
        nfpr: int | None = None,
        cr: str | None = None,
        ludocid: str | None = None,
        lsig: str | None = None,
        kgmid: str | None = None,
        si: str | None = None,
        ibp: str | None = None,
        uds: str | None = None,
        google_domain: str | None = None,
        lat: float | None = None,
        lon: float | None = None,
        radius: float | None = None,
        color_scheme: Literal["light", "dark"] | None = None,
        tbm: Literal["isch", "lcl", "vid", "nws", "shop", "pts", "bks"] | None = None,
        udm: str | None = None,
        no_cache: bool = False,
        as_dt: str | None = None,
        as_epq: str | None = None,
        as_eq: str | None = None,
        as_lq: str | None = None,
        as_nlo: str | None = None,
        as_nhi: str | None = None,
        as_oq: str | None = None,
        as_q: str | None = None,
        as_qdr: str | None = None,
        as_rq: str | None = None,
        as_sitesearch: str | None = None,
        oq: str | None = None,
        sourceid: str | None = None,
        ie: str | None = None,
        user_agent: str | None = None,
        require_resolved_links: bool = False,
        output: Literal["json", "html"] = "json",
    ) -> dict[str, Any] | str:
        """Google Light Search: organic results only, each with its own URL.

        Calls ``GET /v1/google/light/search``. Costs 10 credits per
        successful request; failed requests (5xx) are not billed. A typical
        answer takes about a second.

        Every organic result's ``link`` is the result's own URL. Light does
        not return Google redirect links, so there is no ``link_token`` on
        Light results and nothing to pass to :meth:`resolve_all`.

        Light returns web results only. Ads, Knowledge Graph, AI Overview,
        People Also Ask, local pack, news, videos and related searches are
        not on Light; use :meth:`search` for them.

        Args:
            q: Search query. Google operators such as ``site:`` and
                ``inurl:`` work.
            gl: Country code (default "us").
            hl: Language code (default "en").
            num: Number of results (1-100).
            start: Result offset (0, 10, 20, ...).
            domain: Google domain (e.g. "google.com", "google.co.uk").
            location: City-level geo-targeting.
            safe: Safe search ("off", "medium", "high").
            device: Accepted and echoed as ``search_metadata.requested_device``
                (default "desktop"). It does not change Light results.
            lr: Language restrict (e.g. "lang_en").
            tbs: Time filter (e.g. "qdr:d" for past 24h).
            uule: UULE encoded location.
            filter: Show omitted results when set to 0.
            nfpr: Set to 1 to disable auto-correction.
            cr: Country restrict.
            ludocid: Not available on Light (422); use :meth:`search`.
            lsig: Not available on Light (422); use :meth:`search`.
            kgmid: Not available on Light (422); use :meth:`search`.
            si: Cached search params token.
            ibp: Not available on Light (422); use :meth:`search`.
            uds: Not available on Light (422); use :meth:`search`.
            google_domain: Alias for domain; Google requests use google.com with country targeting.
            lat: Latitude; supply together with lon instead of location or uule.
            lon: Longitude; supply together with lat.
            radius: Accuracy in meters; needs lat/lon or a city with a known center.
            color_scheme: Google color scheme.
            tbm: Not available on Light (422): Light is web results only. Use
                :meth:`search` or the dedicated vertical APIs.
            udm: ``"14"`` or ``"web"`` only; any other value gets a 422.
            no_cache: No effect: ScrapeBadger no longer caches responses, so
                every call is a fresh Google fetch. Kept for compatibility.
            as_dt: Site restriction mode: i includes, e excludes as_sitesearch.
            as_epq: Exact phrase.
            as_eq: Words to exclude.
            as_lq: Find pages linking to this URL; availability depends on Google.
            as_nlo: Numeric range minimum.
            as_nhi: Numeric range maximum.
            as_oq: Match any of these words.
            as_q: Additional query words.
            as_qdr: Time range, such as d, w, m or y1.
            as_rq: Related URL; availability depends on Google.
            as_sitesearch: Restrict results to a site.
            oq: Original query sent to Google. Defaults to q; an empty string omits it.
            sourceid: Google source identifier. Defaults to chrome; an empty string omits it.
            ie: Google input encoding hint. Defaults to UTF-8; an empty string omits it.
            user_agent: Accepted; ``search_metadata.custom_user_agent`` tells
                whether it was sent. It does not change Light results.
            require_resolved_links: Accepted for compatibility with
                :meth:`search`. It has no effect on Light results.
            output: ``"json"`` (default) returns the response below;
                ``"html"`` returns Google's results page HTML as a string.

        Returns:
            A dict. Fields without a value are left out, so there are no
            ``None`` values:

            - ``search_parameters``: ``gl_requested``, ``domain_requested``
              and ``google_parameters``, the Google parameters the query was
              sent with (always ``q``, ``gl``, ``hl`` and ``num``; ``start``,
              ``safe``, ``tbs``, ``lr``, ``cr``, ``nfpr``, ``filter``,
              ``uule`` and the ``as_*`` parameters when given).
              ``location_requested``, ``location_resolved``,
              ``uule_requested``, ``lat``, ``lon`` and ``radius`` only when
              the request has them.
            - ``search_metadata``: ``requested_device``,
              ``custom_user_agent``, ``serp_quality`` (``"ok"``) and
              ``organic_results_source`` (``"lightweight"``).
            - ``search_information``: ``query_displayed`` and ``url``, the
              Google search URL for the query.
            - ``organic_results``: ``position``, ``title``, ``link``,
              ``displayed_link``, ``snippet``, ``rank`` and ``page_rank``.
              ``rank`` and ``page_rank`` equal ``position``.
              ``displayed_link`` and ``snippet`` can be missing on a result.
              ``[]`` when Google has no results for the query.
            - ``pagination``: ``current``, the page number as a string.

            With ``output="html"``, a string instead.

        Raises:
            ValidationError: 422 for ``tbm``, a ``udm`` other than ``"14"``
                or ``"web"``, ``ludocid``, ``lsig``, ``kgmid``, ``ibp`` or
                ``uds``. Light is web results only; use :meth:`search`.
            ServerError: 503 with ``Retry-After: 1`` when the results could
                not be fetched this time. It is not billed. The SDK retries
                it first, like other 5xx.

        Example:
            ```python
            serp = await client.google.search.light("vinted scraper api", num=20)
            for result in serp["organic_results"]:
                print(result["position"], result["title"], result["link"])
            ```
        """
        params: dict[str, Any] = {
            "google_domain": google_domain,
            "lat": lat,
            "lon": lon,
            "radius": radius,
            "color_scheme": color_scheme,
            "tbm": tbm,
            "udm": udm,
            "no_cache": no_cache,
            "as_dt": as_dt,
            "as_epq": as_epq,
            "as_eq": as_eq,
            "as_lq": as_lq,
            "as_nlo": as_nlo,
            "as_nhi": as_nhi,
            "as_oq": as_oq,
            "as_q": as_q,
            "as_qdr": as_qdr,
            "as_rq": as_rq,
            "as_sitesearch": as_sitesearch,
            "oq": oq,
            "sourceid": sourceid,
            "ie": ie,
            "user_agent": user_agent,
            "output": output,
            "q": q,
            "gl": gl,
            "hl": hl,
            "num": num,
            "start": start,
            "domain": domain,
            "location": location,
            "safe": safe,
            "device": device,
            "lr": lr,
            "tbs": tbs,
            "uule": uule,
            "filter": filter,
            "nfpr": nfpr,
            "cr": cr,
            "ludocid": ludocid,
            "lsig": lsig,
            "kgmid": kgmid,
            "si": si,
            "ibp": ibp,
            "uds": uds,
        }
        if require_resolved_links:
            params["require_resolved_links"] = True
        if output == "html":
            body, _, _ = await self._client.get_raw("/v1/google/light/search", params=params)
            return body.decode("utf-8")
        return await self._client.get("/v1/google/light/search", params=params)

    async def resolve(self, results: list[dict[str, Any]]) -> dict[str, Any]:
        """Get the real URLs of results whose ``link`` is a Google redirect.

        Calls ``POST /v1/google/resolve`` once. Costs no credits.

        A result from :meth:`search` whose ``link`` is still a Google
        redirect (``https://www.google.com/goto?url=...``) has a
        ``link_token``. Google limits how fast the links of one result page
        can be followed, so a row can come back not ready, with the number of
        seconds to wait. :meth:`resolve_all` does the waiting and retrying
        for you. :meth:`light` results already have their own URL in
        ``link`` and need no resolving.

        Args:
            results: 1 to 25 rows. Each row needs a non-empty string
                ``link_token``. Any other fields are returned unchanged on
                the row, so ``organic_results`` items can be sent as they
                are.

        Returns:
            ``{"results": [...], "retry_after_seconds": int | None}``. The
            rows come back in the order sent. Each row is one of:

            - resolved: ``link`` is the result's own URL. The row has no
              ``link_token``, ``retry_after_seconds`` or ``error``.
            - not ready: the row has ``link_token`` and
              ``retry_after_seconds`` (1 or more). Wait that many seconds,
              then send the row again. The token can differ from the one
              sent: always keep the latest. ``link`` is as sent.
            - failed: the row has ``link_token`` as sent and ``error`` (a
              string). Do not send it again.

            The top-level ``retry_after_seconds`` is the smallest wait among
            the not-ready rows, or ``None`` when no row is waiting. Sending
            a token before its wait is over is not an error: the row comes
            back not ready with the wait that is left.

        Raises:
            ValidationError: 422 for an empty list, more than 25 rows, or a
                row without ``link_token``.
            ServerError: 503 when link resolution is temporarily
                unavailable. The SDK retries it first, like other 5xx.
        """
        return await self._client.post("/v1/google/resolve", json={"results": results})

    async def resolve_all(
        self, results: list[dict[str, Any]], *, max_wait: float = 240.0
    ) -> list[dict[str, Any]]:
        """Resolve every result link, waiting between requests as the API asks.

        Calls :meth:`resolve` with the rows that have a ``link_token``, at
        most 25 per request, then sleeps the smallest ``retry_after_seconds``
        returned (at least 1 second) and sends the rows that are still not
        ready again. It stops when no row is waiting or when ``max_wait``
        seconds have passed. Costs no credits.

        Polling this way, all ten links of a result page are usually known
        45 to 70 seconds after the search. Once the result page is about 160
        seconds old, every remaining link resolves in a single request.

        Args:
            results: Result rows, normally a search response's
                ``organic_results``. Rows without a ``link_token`` are
                returned as they are and never sent. The list and its rows
                are not modified.
            max_wait: Stop after this many seconds (default 240). The last
                sleep is cut so that it does not pass this limit. With 0,
                each row is sent once.

        Returns:
            A new list with one row per input row, in the same order. Each
            row that had a ``link_token`` is in one of the states described
            in :meth:`resolve`:

            - resolved: ``link`` is the result's own URL.
            - failed: the row has ``error``. It is not sent again.
            - not ready: ``max_wait`` passed first. The row has its latest
              ``link_token`` and ``retry_after_seconds``, so you can pass it
              to :meth:`resolve` or :meth:`resolve_all` later. No exception
              is raised for these rows.

        Raises:
            ScrapeBadgerError: A request failed (see :meth:`resolve`).

        Example:
            ```python
            serp = await client.google.search.search("python 3.13")
            results = await client.google.search.resolve_all(serp["organic_results"])
            for result in results:
                if result.get("error"):
                    print("failed:", result["error"])
                elif result.get("link_token"):
                    print("not ready, wait", result["retry_after_seconds"], "s")
                else:
                    print(result["link"])
            ```
        """
        rows = [dict(row) for row in results]
        deadline = monotonic() + max_wait
        waiting = [i for i, row in enumerate(rows) if _is_waiting(row)]
        while waiting:
            waits: list[float] = []
            for start in range(0, len(waiting), _RESOLVE_MAX_ROWS):
                chunk = waiting[start : start + _RESOLVE_MAX_ROWS]
                response = await self.resolve([rows[i] for i in chunk])
                for i, row in zip(chunk, response.get("results") or [], strict=False):
                    if isinstance(row, dict):
                        rows[i] = row
                wait = response.get("retry_after_seconds")
                if isinstance(wait, int | float):
                    waits.append(wait)
            waiting = [i for i in waiting if _is_waiting(rows[i])]
            remaining = deadline - monotonic()
            if not waiting or remaining <= 0:
                break
            delay = max(min(waits, default=_RESOLVE_MIN_WAIT_S), _RESOLVE_MIN_WAIT_S)
            await asyncio.sleep(min(delay, remaining))
        return rows
