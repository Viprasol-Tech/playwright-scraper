"""Offline tests for user-agent rotation.

Part of Playwright Scraper by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

import pytest

from playwright_scraper.user_agents import DEFAULT_USER_AGENTS, UserAgentRotator


def test_cycles_through_pool() -> None:
    rotator = UserAgentRotator(["a", "b", "c"])
    assert [rotator.next() for _ in range(4)] == ["a", "b", "c", "a"]


def test_default_pool_used_when_none() -> None:
    rotator = UserAgentRotator()
    assert rotator.size == len(DEFAULT_USER_AGENTS)
    assert rotator.next() == DEFAULT_USER_AGENTS[0]


def test_empty_pool_rejected() -> None:
    with pytest.raises(ValueError, match="empty"):
        UserAgentRotator([])
