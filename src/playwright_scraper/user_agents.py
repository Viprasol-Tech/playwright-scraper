"""User-agent rotation.

Part of Playwright Scraper by Viprasol Tech Private Limited (https://viprasol.com).
"""

from __future__ import annotations

from collections.abc import Sequence

DEFAULT_USER_AGENTS: tuple[str, ...] = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0 Safari/537.36",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 "
    "(KHTML, like Gecko) Version/17.4 Safari/605.1.15",
    "Mozilla/5.0 (X11; Linux x86_64; rv:125.0) Gecko/20100101 Firefox/125.0",
)


class UserAgentRotator:
    """Cycle deterministically through a pool of user-agent strings."""

    def __init__(self, agents: Sequence[str] | None = None) -> None:
        pool = tuple(agents) if agents is not None else DEFAULT_USER_AGENTS
        if not pool:
            msg = "user-agent pool must not be empty"
            raise ValueError(msg)
        self._agents = pool
        self._index = 0

    def next(self) -> str:
        """Return the next user agent, wrapping around the pool."""
        agent = self._agents[self._index % len(self._agents)]
        self._index += 1
        return agent

    @property
    def size(self) -> int:
        """Number of user agents in the pool."""
        return len(self._agents)
