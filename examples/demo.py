"""Offline demo of Playwright Scraper using the FakeFetcher.

Run with: python examples/demo.py

Part of Playwright Scraper by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

from playwright_scraper import (
    FakeFetcher,
    LinkParser,
    RateLimiter,
    Scraper,
    UserAgentRotator,
)
from playwright_scraper.retry import RetryPolicy

PAGE_1 = """
<html><body>
  <a href="/item/1">Item One</a>
  <a href="/item/2">Item Two</a>
  <a href="/page/2">Next</a>
</body></html>
"""

PAGE_2 = """
<html><body>
  <a href="/item/3">Item Three</a>
</body></html>
"""


def main() -> None:
    fetcher = FakeFetcher(
        {
            "https://demo.example/page/1": PAGE_1,
            "https://demo.example/page/2": PAGE_2,
        }
    )
    scraper = Scraper(
        fetcher,
        LinkParser(),
        retry_policy=RetryPolicy(max_attempts=3, base_delay=0.1),
        rate_limiter=RateLimiter(0.0),
        user_agents=UserAgentRotator(),
    )

    def next_url(_result: object, items: list[dict[str, str]]) -> str | None:
        for item in items:
            if item["href"].endswith("/page/2"):
                return "https://demo.example/page/2"
        return None

    result = scraper.paginate("https://demo.example/page/1", next_url)
    print(f"Scraped {result.page_count} page(s).")
    for item in result.items:
        if "/item/" in item["href"]:
            print(f"  - {item['text']} -> {item['href']}")


if __name__ == "__main__":
    main()
