"""Fetcher abstraction plus offline (Fake) and Playwright implementations.

Part of Playwright Scraper by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Iterable, Mapping
from typing import TYPE_CHECKING

from playwright_scraper.models import FetchResult

if TYPE_CHECKING:  # pragma: no cover - typing only
    from types import TracebackType


class FetchError(RuntimeError):
    """Raised when a fetch fails in a way that may be retried."""


class Fetcher(ABC):
    """Abstract base class for anything that turns a URL into HTML."""

    @abstractmethod
    def fetch(self, url: str, *, user_agent: str | None = None) -> FetchResult:
        """Fetch ``url`` and return a :class:`FetchResult`."""
        raise NotImplementedError

    def close(self) -> None:
        """Release any held resources. No-op by default."""

    def __enter__(self) -> Fetcher:
        return self

    def __exit__(
        self,
        exc_type: type[BaseException] | None,
        exc: BaseException | None,
        tb: TracebackType | None,
    ) -> None:
        self.close()


class FakeFetcher(Fetcher):
    """An in-memory fetcher that serves fixture HTML — no browser, no network.

    Routes map a URL to either a static HTML string or an iterable of
    responses consumed one per call. An iterable lets tests simulate
    transient failures (raise) followed by an eventual success.
    """

    def __init__(
        self,
        routes: Mapping[str, str | Iterable[str | Exception]] | None = None,
        *,
        default_status: int = 200,
    ) -> None:
        self._static: dict[str, str] = {}
        self._queues: dict[str, list[str | Exception]] = {}
        self._default_status = default_status
        self.calls: list[tuple[str, str | None]] = []
        for url, value in (routes or {}).items():
            self.add(url, value)

    def add(self, url: str, value: str | Iterable[str | Exception]) -> None:
        """Register a route. ``value`` is HTML or an iterable of responses."""
        if isinstance(value, str):
            self._static[url] = value
        else:
            self._queues[url] = list(value)

    def fetch(self, url: str, *, user_agent: str | None = None) -> FetchResult:
        self.calls.append((url, user_agent))
        if url in self._queues:
            queue = self._queues[url]
            if not queue:
                raise FetchError(f"no more queued responses for {url}")
            item = queue.pop(0)
            if isinstance(item, Exception):
                raise item
            return FetchResult(url=url, status=self._default_status, html=item)
        if url in self._static:
            return FetchResult(
                url=url, status=self._default_status, html=self._static[url]
            )
        return FetchResult(url=url, status=404, html="")


class PlaywrightFetcher(Fetcher):
    """A real fetcher backed by Playwright (imported lazily on first use).

    Importing :mod:`playwright` only happens inside :meth:`_ensure_browser`,
    so the core library and its test-suite stay fully browser-free.
    """

    def __init__(
        self,
        *,
        headless: bool = True,
        timeout_ms: int = 30_000,
        browser: str = "chromium",
    ) -> None:
        self._headless = headless
        self._timeout_ms = timeout_ms
        self._browser_name = browser
        self._playwright: object | None = None
        self._browser: object | None = None

    def _ensure_browser(self) -> object:
        if self._browser is not None:
            return self._browser
        try:
            from playwright.sync_api import sync_playwright  # noqa: PLC0415
        except ImportError as exc:  # pragma: no cover - exercised w/o extra
            msg = (
                "PlaywrightFetcher requires the 'playwright' extra. "
                "Install with: pip install 'playwright-scraper[playwright]' "
                "&& playwright install"
            )
            raise FetchError(msg) from exc
        self._playwright = sync_playwright().start()
        launcher = getattr(self._playwright, self._browser_name)
        self._browser = launcher.launch(headless=self._headless)
        return self._browser

    def fetch(  # pragma: no cover - requires a real browser
        self, url: str, *, user_agent: str | None = None
    ) -> FetchResult:
        browser = self._ensure_browser()
        context = browser.new_context(  # type: ignore[attr-defined]
            user_agent=user_agent
        )
        try:
            page = context.new_page()
            response = page.goto(url, timeout=self._timeout_ms)
            status = response.status if response is not None else 0
            html = page.content()
            headers = dict(response.headers) if response is not None else {}
            return FetchResult(url=url, status=status, html=html, headers=headers)
        finally:
            context.close()

    def close(self) -> None:  # pragma: no cover - requires a real browser
        if self._browser is not None:
            self._browser.close()  # type: ignore[attr-defined]
            self._browser = None
        if self._playwright is not None:
            self._playwright.stop()  # type: ignore[attr-defined]
            self._playwright = None
