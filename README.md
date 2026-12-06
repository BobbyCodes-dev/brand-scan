# brand-scan

> Check a brand name across domains, social handles, and Discord vanity invites — before you register anything.

[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB.svg)](https://www.python.org/)
[![Stars](https://img.shields.io/github/stars/BobbyCodes-dev/brand-scan?style=social)](https://github.com/BobbyCodes-dev/brand-scan)

Built for the **"claim everything first"** workflow: pick a name, scan it, then grab the free handles and domains in one pass.

---

## Features

- **Domains** — DNS resolution + `whois` for every TLD you care about
- **Socials** — 22 platforms: GitHub, X/Twitter, Instagram, TikTok, YouTube, Reddit (user + sub), Twitch, Pinterest, Medium, Telegram, Bluesky, Threads, LinkedIn (person + company), Hacker News, Stack Overflow, Docker Hub, Kaggle, npm, PyPI
- **Discord** — vanity invite availability via the public invite endpoint
- **Two interfaces** — fast CLI for scripting, or a clean web GUI in your browser
- **JSON output** — pipe into other tools
- **Zero heavy deps** — only `requests`; `whois` CLI optional

## Quickstart

```bash
git clone https://github.com/BobbyCodes-dev/brand-scan.git
cd brand-scan
pip install -r requirements.txt
```

### Web GUI (recommended)

```bash
python3 brand_scan.py --web
```

Opens `http://127.0.0.1:8787` in your browser. Enter one or more names, pick TLDs, hit **Scan**. Results are color-coded **FREE / TAKEN / ?** with per-name tabs and filters.

```bash
python3 brand_scan.py --web --port 9000 --no-open   # custom port, no auto-open
```

### CLI

```bash
python3 brand_scan.py mybrand
python3 brand_scan.py mybrand altname --tlds com,dev,io,ai
python3 brand_scan.py mybrand --json > report.json
python3 brand_scan.py mybrand --platforms "GitHub,X/Twitter,Discord invite"
```

Sample output:

```
=== mybrand ===
KIND     TARGET                                 STATUS   DETAIL
------------------------------------------------------------------------------------------
domain   mybrand.com                            FREE     DNS: no DNS; whois: AVAILABLE
domain   mybrand.dev                            TAKEN    DNS: resolves; whois: taken
social   GitHub                                 TAKEN    taken
social   Discord invite                         FREE     AVAILABLE
...
Summary: 12 free, 9 taken, 2 unknown
```

## Interfaces

| Mode | Command | Best for |
|------|---------|----------|
| Web GUI | `python3 brand_scan.py --web` | Visual review, sharing with a client |
| CLI | `python3 brand_scan.py <name>` | Scripting, CI, batch checks |
| JSON | `... --json` | Feeding into other tools |

## Caveats

- **Heuristic only.** Always verify before registering or launching a brand.
- Some platforms (Medium, npm) sit behind 403s and report `?` — check those by hand.
- Anti-bot / rate limits can cause false `taken` or `unknown` results.
- Discord vanity URLs (`discord.gg/name`) are guild-specific and may differ from invite codes.

## Requirements

- Python 3.10+
- `requests` (see `requirements.txt`)
- `whois` CLI (optional, recommended) — install via your package manager

## Contributing

PRs welcome. Ideas: more platforms, RDAP-based domain checks, export to CSV/Markdown, bulk CSV input.

## License

[MIT](LICENSE) © Bobby Dykes (bobbycodes.dev)
