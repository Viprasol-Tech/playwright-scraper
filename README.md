<p align="center"><img src="docs/assets/logo.png" width="120"></p>

# Playwright Scraper

> A resilient web scraper built around Playwright — with a core that's fully testable **without a browser or network**.

*Built and maintained by [Viprasol Tech](https://viprasol.com) — Fintech Experts. Full-Stack Builders.*

<p align="center">
  <img src="https://img.shields.io/github/actions/workflow/status/Viprasol-Tech/playwright-scraper/ci.yml?style=flat-square" alt="CI">
  <img src="https://img.shields.io/badge/license-MIT-green?style=flat-square" alt="MIT">
  <img src="https://img.shields.io/badge/python-3.11%2B-blue?style=flat-square" alt="Python">
  <img src="https://img.shields.io/badge/ruff-checked-261230?style=flat-square&logo=ruff" alt="ruff">
  <a href="https://t.me/viprasol_help"><img src="https://img.shields.io/badge/Telegram-chat-26A5E4?style=flat-square&logo=telegram&logoColor=white" alt="Telegram"></a>
  <img src="https://img.shields.io/github/stars/Viprasol-Tech/playwright-scraper?style=flat-square" alt="Stars">
</p>

## ✨ Features

- 🧪 **Browser-free testable core** — a `Fetcher` ABC + `FakeFetcher` serve fixture HTML from disk or a dict.
- 🎭 **Optional Playwright backend** — lazily imported so the core has zero hard dependencies.
- 🔁 **Retry with exponential backoff** — configurable attempts, factor, and capped delay.
- 🐢 **Polite rate limiting** — injectable clock keeps tests instant and deterministic.
- 📄 **Pagination orchestration** — follow "next" links with a cap and loop-guard.
- 🧩 **Pluggable parsers** — stdlib `html.parser`-based `LinkParser` and `TextParser`.
- 🪪 **User-agent rotation** — cycle a configurable pool of UAs.
- 📦 **Typed result models** — frozen dataclasses for pages and items.
- 🧵 **Dependency-injected everything** — clock, sleeper, fetcher, parser all swappable.
- 🛡️ **mypy strict + ruff clean** — typed, linted, and CI-gated across 3 OSes.
- 🐳 **Docker-ready** — ship the scraper anywhere.

## 🚀 Quickstart

```bash
pip install playwright-scraper            # core only, no browser
pip install "playwright-scraper[playwright]"   # with the real browser backend
playwright install                         # download browser binaries (only if using Playwright)
```

## 🧑‍💻 Usage

```python
from playwright_scraper import FakeFetcher, TextParser, Scraper

# Offline: serve fixture HTML — no browser, no network.
fetcher = FakeFetcher({"https://example.com/": "<p>Hello</p><p>World</p>"})
scraper = Scraper(fetcher, TextParser("p"))

page = scraper.scrape("https://example.com/")
print([item["text"] for item in page.items])   # ['Hello', 'World']
```

```python
# Production: swap in the real Playwright backend — same Scraper API.
from playwright_scraper.fetchers import PlaywrightFetcher

with PlaywrightFetcher(headless=True) as fetcher:
    scraper = Scraper(fetcher, TextParser("h1"))
    page = scraper.scrape("https://viprasol.com/")
```

Try the offline demo:

```bash
python examples/demo.py
```

## 🗺️ Roadmap

- [x] Browser-free core with `FakeFetcher`
- [x] Retry, rate limiting, pagination, UA rotation
- [ ] Async fetcher interface
- [ ] CSS-selector parser
- [ ] Pluggable result sinks (CSV / JSONL / SQLite)
- [ ] Distributed crawl queue

## 🤝 Contributing

Contributions are welcome! Please read [CONTRIBUTING.md](CONTRIBUTING.md) and our
[Code of Conduct](CODE_OF_CONDUCT.md) before opening a PR.

## 📬 Contact — Viprasol Tech Private Limited

- 🌐 Website: [viprasol.com](https://viprasol.com)
- ✉️ Email: [support@viprasol.com](mailto:support@viprasol.com)
- 💬 Telegram: [t.me/viprasol_help](https://t.me/viprasol_help) · 📱 WhatsApp: +91 96336 52112
- 🐙 GitHub: [@Viprasol-Tech](https://github.com/Viprasol-Tech) · 💼 [LinkedIn](https://www.linkedin.com/in/viprasol/) · 𝕏 [@viprasol](https://twitter.com/viprasol)

> *Viprasol Tech — fintech software, algorithmic trading systems, MT4/MT5 bots, AI voice agents, and B2B SaaS. Need a custom build? [Get in touch](mailto:support@viprasol.com).*

## 📄 License

MIT © 2025 Viprasol Tech Private Limited — see [LICENSE](LICENSE).
