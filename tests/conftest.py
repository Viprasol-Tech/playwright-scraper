"""Shared pytest fixtures (offline only).

Part of Playwright Scraper by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

from pathlib import Path

import pytest

FIXTURES = Path(__file__).parent / "fixtures"


@pytest.fixture
def page1_html() -> str:
    return (FIXTURES / "page1.html").read_text(encoding="utf-8")


@pytest.fixture
def page2_html() -> str:
    return (FIXTURES / "page2.html").read_text(encoding="utf-8")
