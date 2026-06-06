"""Offline tests for retry-with-backoff.

Part of Playwright Scraper by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

import pytest

from playwright_scraper.retry import RetryPolicy, retry_call


def test_succeeds_first_try_no_sleep() -> None:
    sleeps: list[float] = []
    result = retry_call(lambda: 42, sleeper=sleeps.append)
    assert result == 42
    assert sleeps == []


def test_retries_then_succeeds() -> None:
    sleeps: list[float] = []
    calls = {"n": 0}

    def flaky() -> str:
        calls["n"] += 1
        if calls["n"] < 3:
            raise ValueError("transient")
        return "ok"

    policy = RetryPolicy(max_attempts=3, base_delay=1.0, factor=2.0)
    result = retry_call(flaky, policy=policy, sleeper=sleeps.append)
    assert result == "ok"
    assert calls["n"] == 3
    # Backoff before attempts 2 and 3: 1.0 then 2.0.
    assert sleeps == [1.0, 2.0]


def test_exhausts_attempts_and_reraises() -> None:
    calls = {"n": 0}

    def always_fail() -> None:
        calls["n"] += 1
        raise RuntimeError("nope")

    policy = RetryPolicy(max_attempts=2, base_delay=0.0)
    with pytest.raises(RuntimeError, match="nope"):
        retry_call(always_fail, policy=policy, sleeper=lambda _: None)
    assert calls["n"] == 2


def test_backoff_is_capped() -> None:
    policy = RetryPolicy(base_delay=10.0, factor=10.0, max_delay=15.0)
    assert policy.delay_for(1) == 0.0
    assert policy.delay_for(2) == 10.0
    assert policy.delay_for(3) == 15.0


def test_only_retries_listed_exceptions() -> None:
    def boom() -> None:
        raise KeyError("unexpected")

    with pytest.raises(KeyError):
        retry_call(boom, retry_on=(ValueError,), sleeper=lambda _: None)


def test_invalid_policy_rejected() -> None:
    with pytest.raises(ValueError, match="max_attempts"):
        RetryPolicy(max_attempts=0)
