# Changelog

All notable changes to this project are documented here. The format is based on
[Keep a Changelog](https://keepachangelog.com/en/1.1.0/) and this project
adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.1.0] - 2025-01-01

### Added

- `Fetcher` ABC with offline `FakeFetcher` and lazy `PlaywrightFetcher`.
- Retry-with-backoff helper (`RetryPolicy`, `retry_call`).
- Polite `RateLimiter` with injectable clock and sleeper.
- `Scraper` orchestrator: single fetch, batch, and pagination with loop guard.
- Pluggable parsers: `LinkParser` and `TextParser` (stdlib `html.parser`).
- `UserAgentRotator` with a default UA pool.
- Typed result models: `FetchResult`, `Page`, `ScrapeResult`.
- Offline test suite (FakeFetcher + fixtures), example demo, and CI matrix.

[0.1.0]: https://github.com/Viprasol-Tech/playwright-scraper/releases/tag/v0.1.0
