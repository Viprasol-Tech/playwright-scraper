"""Offline integration tests for the Scraper orchestrator.

Part of Playwright Scraper by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

from playwright_scraper.fetchers import FakeFetcher, FetchError
from playwright_scraper.parsers import LinkParser, TextParser
from playwright_scraper.rate_limiter import RateLimiter
from playwright_scraper.retry import RetryPolicy
from playwright_scraper.scraper import Scraper
from playwright_scraper.user_agents import UserAgentRotator


def test_scrape_single_page(page1_html: str) -> None:
    fetcher = FakeFetcher({"https://x/": page1_html})
    scraper = Scraper(fetcher, TextParser("p"))
    page = scraper.scrape("https://x/")
    assert page.status == 200
    assert [i["text"] for i in page.items] == [
        "First paragraph.",
        "Second paragraph.",
    ]


def test_scrape_retries_transient_failure(page1_html: str) -> None:
    fetcher = FakeFetcher({"https://x/": [FetchError("boom"), page1_html]})
    scraper = Scraper(
        fetcher,
        TextParser("p"),
        retry_policy=RetryPolicy(max_attempts=2, base_delay=0.0),
        sleeper=lambda _: None,
    )
    page = scraper.scrape("https://x/")
    assert len(page.items) == 2
    assert len(fetcher.calls) == 2


def test_scrape_rotates_user_agents(page1_html: str) -> None:
    fetcher = FakeFetcher({"https://x/": page1_html, "https://y/": page1_html})
    rotator = UserAgentRotator(["UA-A", "UA-B"])
    scraper = Scraper(fetcher, TextParser("p"), user_agents=rotator)
    scraper.scrape("https://x/")
    scraper.scrape("https://y/")
    assert [ua for _, ua in fetcher.calls] == ["UA-A", "UA-B"]


def test_scrape_uses_rate_limiter(page1_html: str) -> None:
    fetcher = FakeFetcher({"https://x/": page1_html, "https://y/": page1_html})
    clock = {"now": 0.0}
    limiter = RateLimiter(
        2.0,
        clock=lambda: clock["now"],
        sleeper=lambda s: clock.__setitem__("now", clock["now"] + s),
    )
    scraper = Scraper(fetcher, TextParser("p"), rate_limiter=limiter)
    scraper.scrape("https://x/")
    scraper.scrape("https://y/")
    assert limiter.sleeps == [2.0]


def test_retries_respect_rate_limiter(page1_html: str) -> None:
    fetcher = FakeFetcher({"https://x/": [FetchError("boom"), page1_html]})
    clock = {"now": 0.0}

    def sleep(seconds: float) -> None:
        clock["now"] += seconds

    limiter = RateLimiter(5.0, clock=lambda: clock["now"], sleeper=sleep)
    scraper = Scraper(
        fetcher,
        TextParser("p"),
        retry_policy=RetryPolicy(max_attempts=2, base_delay=0.5),
        rate_limiter=limiter,
        sleeper=sleep,
    )
    scraper.scrape("https://x/")
    # The 0.5s backoff counts towards the 5s interval; the limiter adds the rest.
    assert limiter.sleeps == [4.5]
    assert clock["now"] == 5.0


def test_pagination_follows_next_links(page1_html: str, page2_html: str) -> None:
    fetcher = FakeFetcher(
        {"https://x/page/1": page1_html, "https://x/page/2": page2_html}
    )
    scraper = Scraper(fetcher, LinkParser())

    def next_url(result: object, items: list[dict[str, str]]) -> str | None:
        for item in items:
            if item["href"].endswith("/page/2"):
                return "https://x/page/2"
        return None

    out = scraper.paginate("https://x/page/1", next_url, max_pages=10)
    assert out.page_count == 2
    assert any(i["href"].endswith("/item/3") for i in out.items)


def test_pagination_respects_max_pages(page1_html: str) -> None:
    fetcher = FakeFetcher({"https://x/p": page1_html})
    scraper = Scraper(fetcher, TextParser("p"))
    out = scraper.paginate("https://x/p", lambda r, i: "https://x/p", max_pages=3)
    # Same URL repeats -> dedup guard stops after the first page.
    assert out.page_count == 1


def test_pagination_stops_at_cap_with_unique_urls() -> None:
    pages = {f"https://x/{n}": "<p>n</p>" for n in range(10)}
    fetcher = FakeFetcher(pages)
    scraper = Scraper(fetcher, TextParser("p"))
    counter = {"n": 0}

    def next_url(result: object, items: list[dict[str, str]]) -> str | None:
        counter["n"] += 1
        return f"https://x/{counter['n']}"

    out = scraper.paginate("https://x/0", next_url, max_pages=4)
    assert out.page_count == 4


def test_scrape_all(page1_html: str, page2_html: str) -> None:
    fetcher = FakeFetcher({"https://a/": page1_html, "https://b/": page2_html})
    scraper = Scraper(fetcher, TextParser("p"))
    out = scraper.scrape_all(["https://a/", "https://b/"])
    assert out.page_count == 2
    assert len(out.items) == 3
