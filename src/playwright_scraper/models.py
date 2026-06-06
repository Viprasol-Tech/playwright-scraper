"""Result data models.

Part of Playwright Scraper by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(frozen=True, slots=True)
class FetchResult:
    """The raw outcome of a single fetch."""

    url: str
    status: int
    html: str
    headers: dict[str, str] = field(default_factory=dict)

    @property
    def ok(self) -> bool:
        """Return ``True`` when the status code indicates success."""
        return 200 <= self.status < 300


@dataclass(frozen=True, slots=True)
class Page:
    """A single parsed page within a scrape run."""

    url: str
    status: int
    items: list[dict[str, str]] = field(default_factory=list)


@dataclass(frozen=True, slots=True)
class ScrapeResult:
    """The aggregate outcome of a (possibly paginated) scrape."""

    pages: list[Page] = field(default_factory=list)

    @property
    def items(self) -> list[dict[str, str]]:
        """Flatten all parsed items across every page."""
        flattened: list[dict[str, str]] = []
        for page in self.pages:
            flattened.extend(page.items)
        return flattened

    @property
    def page_count(self) -> int:
        """Return the number of pages collected."""
        return len(self.pages)
