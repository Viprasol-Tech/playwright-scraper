"""Retry-with-backoff helper.

Part of Playwright Scraper by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

import time
from collections.abc import Callable
from dataclasses import dataclass
from typing import TypeVar

T = TypeVar("T")


@dataclass(frozen=True, slots=True)
class RetryPolicy:
    """Configuration for exponential backoff retries."""

    max_attempts: int = 3
    base_delay: float = 0.5
    factor: float = 2.0
    max_delay: float = 30.0

    def __post_init__(self) -> None:
        if self.max_attempts < 1:
            msg = "max_attempts must be >= 1"
            raise ValueError(msg)
        if self.base_delay < 0:
            msg = "base_delay must be non-negative"
            raise ValueError(msg)
        if self.factor < 1:
            msg = "factor must be >= 1"
            raise ValueError(msg)

    def delay_for(self, attempt: int) -> float:
        """Return the backoff delay (seconds) before the given attempt (1-based)."""
        if attempt <= 1:
            return 0.0
        raw = self.base_delay * (self.factor ** (attempt - 2))
        return min(raw, self.max_delay)


def retry_call(
    func: Callable[[], T],
    *,
    policy: RetryPolicy | None = None,
    retry_on: tuple[type[Exception], ...] = (Exception,),
    sleeper: Callable[[float], None] = time.sleep,
) -> T:
    """Call ``func`` with retries on the configured exceptions.

    Re-raises the final exception once attempts are exhausted.
    """
    active = policy or RetryPolicy()
    last_exc: Exception | None = None
    for attempt in range(1, active.max_attempts + 1):
        delay = active.delay_for(attempt)
        if delay > 0:
            sleeper(delay)
        try:
            return func()
        except retry_on as exc:
            last_exc = exc
    assert last_exc is not None  # noqa: S101 - guaranteed by loop above
    raise last_exc
