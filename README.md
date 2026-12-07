<div align="center">

# brand-scan

**Check a brand name across domains, social handles, and Discord vanity invites — before you register anything.**

[![License: MIT](https://img.shields.io/badge/license-MIT-32eba8?style=for-the-badge&labelColor=0b0d10)](LICENSE)
[![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-3776AB?style=for-the-badge&labelColor=0b0d10)](https://www.python.org/)
[![Stars](https://img.shields.io/github/stars/BobbyCodes-dev/brand-scan?style=for-the-badge&labelColor=0b0d10&color=32eba8)](https://github.com/BobbyCodes-dev/brand-scan)
[![Last Commit](https://img.shields.io/github/last-commit/BobbyCodes-dev/brand-scan?style=for-the-badge&labelColor=0b0d10&color=32eba8)](https://github.com/BobbyCodes-dev/brand-scan/commits/main)

Built for the **"claim everything first"** workflow: pick a name, scan it, then grab the free handles and domains in one pass.

[🚀 Quickstart](#-quickstart) · [🖥️ Web GUI](#-web-gui) · [⌨️ CLI](#-cli) · [⚠️ Caveats](#-caveats)

</div>

---

## 👀 Preview

```
┌─────────────────────────────────────────────────────────────────────┐
│  B  brand-scan                                                      │
│     Check a brand name across domains, socials, and Discord invites │
├─────────────────────────────────────────────────────────────────────┤
│  Brand name(s)        │  TLDs                                       │
│  ┌───────────────┐    │  ┌───────────────────────────────────────┐   │
│  │ mybrand       │    │  │ com,net,org,io,dev,app,co,me,xyz... │   │
│  └───────────────┘    │  └───────────────────────────────────────┘   │
│  [ Scan ]  [ Clear ]  spinner  "Done — 1 name(s)."                  │
├─────────────────────────────────────────────────────────────────────┤
│  [mybrand]                                                          │
│  ● 12 free   ● 9 taken   ● 2 unknown                                 │
│  [All] [Free only] [Taken only] [Unknown]                           │
│  ┌──────┬──────────────────┬────────────────────────┐                │
│  │ FREE │ mybrand.com      │ DNS: no DNS; whois:... │                │
│  │ TAKEN│ mybrand.dev      │ DNS: resolves; ...     │                │
│  │ FREE │ Discord invite   │ AVAILABLE              │                │
│  └──────┴──────────────────┴────────────────────────┘                │
└─────────────────────────────────────────────────────────────────────┘
```


---

## ✨ Features

| | Feature | Details |
|---|---|---|
| 🌐 | **Domains** | DNS resolution + `whois` for every TLD you care about |
| 👤 | **Socials** | 22 platforms — GitHub, X/Twitter, Instagram, TikTok, YouTube, Reddit (user + sub), Twitch, Pinterest, Medium, Telegram, Bluesky, Threads, LinkedIn (person + company), Hacker News, Stack Overflow, Docker Hub, Kaggle, npm, PyPI |
| 💬 | **Discord** | Vanity invite availability via the public invite endpoint |
| 🖥️ | **Two interfaces** | Fast CLI for scripting, or a clean web GUI in your browser |
| 📦 | **JSON output** | Pipe into other tools |
| 🪶 | **Lightweight** | Only `requests`; `whois` CLI optional |

---

## 🚀 Quickstart

```bash
git clone https://github.com/BobbyCodes-dev/brand-scan.git
cd brand-scan
pip install -r requirements.txt
```

---

## 🖥️ Web GUI

```bash
python3 brand_scan.py --web
```

Opens `http://127.0.0.1:8787` in your browser. Enter one or more names, pick TLDs, hit **Scan**. Results are color-coded **FREE / TAKEN / ?** with per-name tabs and filters.

```bash
python3 brand_scan.py --web --port 9000 --no-open   # custom port, no auto-open
```

---

## ⌨️ CLI

```bash
python3 brand_scan.py mybrand
python3 brand_scan.py mybrand altname --tlds com,dev,io,ai
python3 brand_scan.py mybrand --json > report.json
python3 brand_scan.py mybrand --platforms "GitHub,X/Twitter,Discord invite"
```

**Sample output:**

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

---

## 📋 Interfaces

| Mode | Command | Best for |
|------|---------|----------|
| 🖥️ Web GUI | `python3 brand_scan.py --web` | Visual review, sharing with a client |
| ⌨️ CLI | `python3 brand_scan.py <name>` | Scripting, CI, batch checks |
| 📦 JSON | `... --json` | Feeding into other tools |

---

## 🔍 How it works

1. **Domains** — resolves DNS; if it resolves, marked taken. Runs `whois` for authoritative availability.
2. **Socials** — HTTP GET each profile URL; `404` → free, `200` → taken (with platform-specific overrides).
3. **Discord** — hits `discord.com/api/v10/invites/{name}`; `404` → free vanity.

All checks run in parallel (thread pool), so a full scan finishes in ~15–30s.

## ⚠️ Caveats

> [!WARNING]
> **Heuristic only.** Always verify before registering or launching a brand.

- Some platforms (Medium, npm) sit behind 403s and report `?` — check those by hand.
- Anti-bot / rate limits can cause false `taken` or `unknown` results.
- Discord vanity URLs (`discord.gg/name`) are guild-specific and may differ from invite codes.

---

## 📦 Requirements

- Python 3.10+
- `requests` (see `requirements.txt`)
- `whois` CLI (optional, recommended) — install via your package manager

---

## 🤝 Contributing

PRs welcome. Ideas: more platforms, RDAP-based domain checks, export to CSV/Markdown, bulk CSV input.

---

## 📄 License

[MIT](LICENSE) © Bobby Dykes ([bobbycodes.dev](https://bobbycodes.dev))

<div align="center">

*Built with ☕ by [BobbyCodes-dev](https://github.com/BobbyCodes-dev)*

</div>
