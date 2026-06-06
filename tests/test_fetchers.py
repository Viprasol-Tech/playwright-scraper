"""Offline tests for the fetcher layer.

Part of Playwright Scraper by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

import pytest

from playwright_scraper.fetchers import FakeFetcher, FetchError


def test_static_route_returns_html() -> None:
    fetcher = FakeFetcher({"https://x/": "<p>hi</p>"})
    result = fetcher.fetch("https://x/")
    assert result.ok
    assert result.status == 200
    assert result.html == "<p>hi</p>"


def test_unknown_url_is_404() -> None:
    fetcher = FakeFetcher()
    result = fetcher.fetch("https://x/missing")
    assert result.status == 404
    assert not result.ok


def test_records_calls_with_user_agent() -> None:
    fetcher = FakeFetcher({"https://x/": "<p>hi</p>"})
    fetcher.fetch("https://x/", user_agent="UA-1")
    assert fetcher.calls == [("https://x/", "UA-1")]


def test_queue_serves_responses_in_order() -> None:
    fetcher = FakeFetcher({"https://x/": ["<p>a</p>", "<p>b</p>"]})
    assert fetcher.fetch("https://x/").html == "<p>a</p>"
    assert fetcher.fetch("https://x/").html == "<p>b</p>"
    with pytest.raises(FetchError):
        fetcher.fetch("https://x/")


def test_queue_can_raise_then_succeed() -> None:
    fetcher = FakeFetcher({"https://x/": [FetchError("boom"), "<p>ok</p>"]})
    with pytest.raises(FetchError):
        fetcher.fetch("https://x/")
    assert fetcher.fetch("https://x/").html == "<p>ok</p>"


def test_context_manager_closes() -> None:
    with FakeFetcher({"https://x/": "<p>hi</p>"}) as fetcher:
        assert fetcher.fetch("https://x/").ok
