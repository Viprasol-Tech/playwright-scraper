"""The orchestration layer that ties fetching, retrying, rate-limiting,
user-agent rotation, parsing, and pagination together.

Part of Playwright Scraper by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

import time
from collections.abc import Callable, Iterable

from playwright_scraper.fetchers import Fetcher
from playwright_scraper.models import FetchResult, Page, ScrapeResult
from playwright_scraper.parsers import Parser
from playwright_scraper.rate_limiter import RateLimiter
from playwright_scraper.retry import RetryPolicy, retry_call
from playwright_scraper.user_agents import UserAgentRotator

NextUrlFn = Callable[[FetchResult, list[dict[str, str]]], str | None]


class Scraper:
    """A resilient scraper composed of independently testable parts."""

    def __init__(
        self,
        fetcher: Fetcher,
        parser: Parser,
        *,
        retry_policy: RetryPolicy | None = None,
        rate_limiter: RateLimiter | None = None,
        user_agents: UserAgentRotator | None = None,
        sleeper: Callable[[float], None] = time.sleep,
    ) -> None:
        self._fetcher = fetcher
        self._parser = parser
        self._retry_policy = retry_policy or RetryPolicy()
        self._rate_limiter = rate_limiter
        self._user_agents = user_agents
        self._sleeper = sleeper

    def _fetch_one(self, url: str) -> FetchResult:
        agent = self._user_agents.next() if self._user_agents is not None else None

        def attempt() -> FetchResult:
            # Inside the retried call, so retries are rate-limited too.
            if self._rate_limiter is not None:
                self._rate_limiter.wait()
            return self._fetcher.fetch(url, user_agent=agent)

        return retry_call(
            attempt,
            policy=self._retry_policy,
            sleeper=self._sleeper,
        )

    def scrape(self, url: str) -> Page:
        """Fetch and parse a single URL into a :class:`Page`."""
        result = self._fetch_one(url)
        items = self._parser.parse(result.html, base_url=result.url)
        return Page(url=result.url, status=result.status, items=items)

    def scrape_all(self, urls: Iterable[str]) -> ScrapeResult:
        """Fetch and parse every URL in ``urls``."""
        return ScrapeResult(pages=[self.scrape(url) for url in urls])

    def paginate(
        self,
        start_url: str,
        next_url: NextUrlFn,
        *,
        max_pages: int = 50,
    ) -> ScrapeResult:
        """Follow pages until ``next_url`` returns ``None`` or the cap is hit."""
        pages: list[Page] = []
        url: str | None = start_url
        seen: set[str] = set()
        while url is not None and len(pages) < max_pages:
            if url in seen:
                break
            seen.add(url)
            result = self._fetch_one(url)
            items = self._parser.parse(result.html, base_url=result.url)
            pages.append(Page(url=result.url, status=result.status, items=items))
            url = next_url(result, items)
        return ScrapeResult(pages=pages)
