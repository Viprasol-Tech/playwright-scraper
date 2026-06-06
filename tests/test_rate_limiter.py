"""Offline tests for the rate limiter (virtual clock, no real sleeps).

Part of Playwright Scraper by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

import pytest

from playwright_scraper.rate_limiter import RateLimiter


class FakeClock:
    def __init__(self) -> None:
        self.now = 0.0

    def __call__(self) -> float:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += seconds


def test_first_call_never_sleeps() -> None:
    clock = FakeClock()
    limiter = RateLimiter(1.0, clock=clock, sleeper=lambda _: None)
    limiter.wait()
    assert limiter.sleeps == []


def test_sleeps_remaining_interval() -> None:
    clock = FakeClock()

    def sleeper(seconds: float) -> None:
        clock.advance(seconds)

    limiter = RateLimiter(1.0, clock=clock, sleeper=sleeper)
    limiter.wait()  # t=0
    clock.advance(0.3)  # only 0.3s elapsed
    limiter.wait()  # must sleep remaining 0.7s
    assert limiter.sleeps == pytest.approx([0.7])


def test_no_sleep_when_interval_already_elapsed() -> None:
    clock = FakeClock()
    limiter = RateLimiter(1.0, clock=clock, sleeper=lambda _: None)
    limiter.wait()
    clock.advance(5.0)
    limiter.wait()
    assert limiter.sleeps == []


def test_negative_interval_rejected() -> None:
    with pytest.raises(ValueError, match="non-negative"):
        RateLimiter(-1.0)
