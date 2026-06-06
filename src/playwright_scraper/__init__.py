"""Playwright Scraper — a resilient, browser-free-testable web scraper.

Part of Playwright Scraper by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

from playwright_scraper.fetchers import FakeFetcher, Fetcher
from playwright_scraper.models import FetchResult, Page, ScrapeResult
from playwright_scraper.parsers import LinkParser, Parser, TextParser
from playwright_scraper.rate_limiter import RateLimiter
from playwright_scraper.scraper import Scraper
from playwright_scraper.user_agents import UserAgentRotator

__all__ = [
    "FakeFetcher",
    "FetchResult",
    "Fetcher",
    "LinkParser",
    "Page",
    "Parser",
    "RateLimiter",
    "ScrapeResult",
    "Scraper",
    "TextParser",
    "UserAgentRotator",
]

__version__ = "0.1.0"
