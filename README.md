# brand-scan

Free CLI to check whether a brand name is available across domains, social
handles, and Discord vanity invites — before you register anything.

Built for the "claim everything first" workflow: pick a name, scan it, then
grab the free handles and domains in one pass.

## Install

```bash
git clone https://github.com/BobbyCodes-dev/brand-scan.git
cd brand-scan
pip install -r requirements.txt
```

Python 3.10+ required. `whois` CLI recommended for domain availability
(install via your package manager).

## Usage

```bash
python3 brand_scan.py mybrand
python3 brand_scan.py mybrand altname --tlds com,dev,io,ai
python3 brand_scan.py mybrand --json > report.json
```

Checks:
- **Domains**: DNS resolution + `whois` for each TLD
- **Socials**: GitHub, X/Twitter, Instagram, TikTok, YouTube, Reddit (user + sub),
  Twitch, Pinterest, Medium, Telegram, Bluesky, Threads, LinkedIn, Hacker News,
  Stack Overflow, Docker Hub, Kaggle, npm, PyPI
- **Discord**: vanity invite availability via the Discord API

## Output

Per-name table: `FREE` / `TAKEN` / `?` (unknown, verify manually). Some
platforms (Medium, npm) sit behind 403s and report `?` — check those by hand.

## Caveats

- Heuristic only. Always verify before registering or launching.
- Rate limits / anti-bot measures on social platforms can cause false
  "taken" or "unknown" results.
- Discord invite check uses the public invite endpoint; vanity URLs
  (discord.gg/name) are guild-specific and may differ.

## License

MIT
