"""Polite, deterministic-by-clock rate limiting.

Part of Playwright Scraper by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

import time
from collections.abc import Callable


class RateLimiter:
    """Enforce a minimum interval between successive actions.

    The clock and sleep functions are injectable so tests can run instantly
    and assert on the requested sleep durations without real delays.
    """

    def __init__(
        self,
        min_interval: float,
        *,
        clock: Callable[[], float] = time.monotonic,
        sleeper: Callable[[float], None] = time.sleep,
    ) -> None:
        if min_interval < 0:
            msg = "min_interval must be non-negative"
            raise ValueError(msg)
        self._min_interval = min_interval
        self._clock = clock
        self._sleeper = sleeper
        self._last: float | None = None
        self.sleeps: list[float] = []

    def wait(self) -> None:
        """Block until at least ``min_interval`` has elapsed since last call."""
        now = self._clock()
        if self._last is not None:
            elapsed = now - self._last
            remaining = self._min_interval - elapsed
            if remaining > 0:
                self.sleeps.append(remaining)
                self._sleeper(remaining)
                now = self._clock()
        self._last = now
