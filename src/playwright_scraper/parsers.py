"""Pluggable parsers built on the stdlib ``html.parser``.

Part of Playwright Scraper by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from html.parser import HTMLParser
from urllib.parse import urljoin


class Parser(ABC):
    """Turn HTML into a list of structured items."""

    @abstractmethod
    def parse(self, html: str, *, base_url: str = "") -> list[dict[str, str]]:
        """Parse ``html`` into a list of dictionaries."""
        raise NotImplementedError


class _LinkCollector(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.links: list[dict[str, str]] = []
        self._href: str | None = None
        self._text: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == "a":
            for name, value in attrs:
                if name == "href" and value is not None:
                    self._href = value
                    self._text = []

    def handle_data(self, data: str) -> None:
        if self._href is not None:
            self._text.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == "a" and self._href is not None:
            self.links.append({"href": self._href, "text": "".join(self._text).strip()})
            self._href = None
            self._text = []


class LinkParser(Parser):
    """Extract anchor links and their text, resolving relative URLs."""

    def parse(self, html: str, *, base_url: str = "") -> list[dict[str, str]]:
        collector = _LinkCollector()
        collector.feed(html)
        collector.close()
        results: list[dict[str, str]] = []
        for link in collector.links:
            href = link["href"]
            resolved = urljoin(base_url, href) if base_url else href
            results.append({"href": resolved, "text": link["text"]})
        return results


class _TagTextCollector(HTMLParser):
    def __init__(self, tag: str) -> None:
        super().__init__(convert_charrefs=True)
        self._target = tag
        self.texts: list[str] = []
        self._depth = 0
        self._buffer: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag == self._target:
            self._depth += 1

    def handle_data(self, data: str) -> None:
        if self._depth > 0:
            self._buffer.append(data)

    def handle_endtag(self, tag: str) -> None:
        if tag == self._target and self._depth > 0:
            self._depth -= 1
            if self._depth == 0:
                text = "".join(self._buffer).strip()
                if text:
                    self.texts.append(text)
                self._buffer = []


class TextParser(Parser):
    """Extract the text content of every element matching a tag name."""

    def __init__(self, tag: str = "p", *, key: str = "text") -> None:
        self._tag = tag
        self._key = key

    def parse(self, html: str, *, base_url: str = "") -> list[dict[str, str]]:
        collector = _TagTextCollector(self._tag)
        collector.feed(html)
        collector.close()
        return [{self._key: text} for text in collector.texts]
