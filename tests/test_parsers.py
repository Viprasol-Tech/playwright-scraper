"""Offline tests for the parsers.

Part of Playwright Scraper by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

from playwright_scraper.parsers import LinkParser, TextParser


def test_link_parser_extracts_links(page1_html: str) -> None:
    parser = LinkParser()
    links = parser.parse(page1_html)
    hrefs = [link["href"] for link in links]
    assert "/item/1" in hrefs
    assert "/item/2" in hrefs
    assert {"href": "/item/1", "text": "Item One"} in links


def test_link_parser_resolves_relative_urls(page1_html: str) -> None:
    parser = LinkParser()
    links = parser.parse(page1_html, base_url="https://shop.example/list")
    hrefs = [link["href"] for link in links]
    assert "https://shop.example/item/1" in hrefs


def test_text_parser_extracts_paragraphs(page1_html: str) -> None:
    parser = TextParser("p")
    items = parser.parse(page1_html)
    texts = [item["text"] for item in items]
    assert texts == ["First paragraph.", "Second paragraph."]


def test_text_parser_custom_tag_and_key(page1_html: str) -> None:
    parser = TextParser("h1", key="heading")
    items = parser.parse(page1_html)
    assert items == [{"heading": "Listing"}]


def test_text_parser_handles_empty_html() -> None:
    assert TextParser("p").parse("") == []
