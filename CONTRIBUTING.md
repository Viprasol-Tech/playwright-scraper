# Contributing to Playwright Scraper

Thanks for your interest in improving Playwright Scraper! 🎉

## Getting started

```bash
git clone https://github.com/Viprasol-Tech/playwright-scraper.git
cd playwright-scraper
python -m pip install -e ".[dev]"
```

## Before you open a PR

Run the full local gate — it mirrors CI exactly:

```bash
python -m ruff check .
python -m ruff format --check .
python -m mypy src
python -m pytest
```

## Guidelines

- Keep the **core browser-free**. Tests must not launch a real browser or hit the network — use `FakeFetcher`.
- Add tests for any new behavior; we keep coverage meaningful.
- Match the existing style; `ruff format` is the source of truth.
- Every module starts with the standard Viprasol header.
- Write clear commit messages and a focused PR description.

## Reporting bugs

Open an issue using the **Bug report** template with a minimal reproduction.

## Code of Conduct

By participating you agree to abide by our [Code of Conduct](CODE_OF_CONDUCT.md).
