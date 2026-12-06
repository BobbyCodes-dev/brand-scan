#!/usr/bin/env python3
"""Brand availability scanner.

Checks whether a brand name is free across common domains, social handles,
and Discord vanity invites. Usage:
    python3 brand_scan.py <name> [<name2> ...] [--tlds com,dev,io] [--json]

Exit: prints a report per name. Not authoritative — verify before registering.
"""
import argparse
import concurrent.futures
import json
import socket
import sys
import time
from urllib.parse import quote

import requests

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")
TIMEOUT = 12

DEFAULT_TLDS = ["com", "net", "org", "io", "dev", "app", "co", "me", "xyz", "tech", "ai", "gg", "sh"]

# platform -> url template (name inserted). "available" heuristic based on status code.
SOCIALS = {
    "GitHub": "https://github.com/{name}",
    "X/Twitter": "https://x.com/{name}",
    "Instagram": "https://www.instagram.com/{name}/",
    "TikTok": "https://www.tiktok.com/@{name}",
    "YouTube": "https://www.youtube.com/@{name}",
    "Reddit (user)": "https://www.reddit.com/user/{name}/",
    "Reddit (sub)": "https://www.reddit.com/r/{name}/",
    "Twitch": "https://www.twitch.tv/{name}",
    "Pinterest": "https://www.pinterest.com/{name}/",
    "Medium": "https://medium.com/@{name}",
    "Telegram": "https://t.me/{name}",
    "Discord invite": "https://discord.com/api/v10/invites/{name}",
    "Bluesky": "https://bsky.app/profile/{name}.bsky.social",
    "Threads": "https://www.threads.net/@{name}",
    "LinkedIn (person)": "https://www.linkedin.com/in/{name}/",
    "LinkedIn (company)": "https://www.linkedin.com/company/{name}/",
    "Hacker News": "https://news.ycombinator.com/user?id={name}",
    "Stack Overflow": "https://stackoverflow.com/users/{name}",
    "Docker Hub": "https://hub.docker.com/u/{name}",
    "Kaggle": "https://www.kaggle.com/{name}",

    "npm": "https://www.npmjs.com/package/{name}",
    "PyPI": "https://pypi.org/project/{name}/",
}

session = requests.Session()
session.headers.update({"User-Agent": UA, "Accept-Language": "en-US,en;q=0.9"})


def check_domain(name, tld):
    fqdn = f"{name}.{tld}"
    # DNS first
    try:
        socket.gethostbyname(fqdn)
        dns = "taken (resolves)"
    except socket.gaierror:
        dns = "no DNS"
    except Exception as e:
        dns = f"dns err: {e}"
    # whois via CLI (best-effort)
    whois_state = "unknown"
    try:
        import subprocess
        out = subprocess.run(["whois", fqdn], capture_output=True, text=True, timeout=20)
        txt = (out.stdout + out.stderr).lower()
        if "no match" in txt or "not found" in txt or "no data found" in txt or "available" in txt:
            whois_state = "AVAILABLE (whois)"
        elif "registrar:" in txt or "creation date" in txt or "domain name:" in txt:
            whois_state = "taken (whois)"
        else:
            whois_state = "unknown (whois)"
    except Exception as e:
        whois_state = f"whois err: {e}"
    available = whois_state.startswith("AVAILABLE")
    return {"type": "domain", "target": fqdn, "available": available,
            "detail": f"{dns}; {whois_state}"}


def check_social(platform, url):
    try:
        r = session.get(url, timeout=TIMEOUT, allow_redirects=True)
        code = r.status_code
        # platform-specific availability signals
        text = r.text.lower()[:2000]
        taken = False
        avail = False
        if platform.startswith("Discord"):
            # 404 = invite not found -> available
            if code == 404:
                avail = True
            elif code == 200:
                taken = True
            else:
                # treat non-200 as unknown
                pass
        elif platform == "GitHub":
            if code == 404:
                avail = True
            elif code == 200 and "not found" not in text:
                taken = True
        elif platform in ("Instagram",):
            if code == 404:
                avail = True
            elif code == 200:
                # instagram returns 200 with "page not found" sometimes
                if "sorry, this page isn't available" in text or "page not found" in text:
                    avail = True
                else:
                    taken = True
        elif platform == "Reddit (user)" or platform == "Reddit (sub)":
            if code == 404:
                avail = True
            elif code == 200:
                if "page not found" in text or "nobody on reddit" in text or "community not found" in text:
                    avail = True
                else:
                    taken = True
        elif platform in ("npm", "PyPI"):
            if code == 404:
                avail = True
            elif code == 200:
                taken = True
        else:
            if code == 404:
                avail = True
            elif code in (200, 301, 302):
                # many sites return 200 for taken profiles; 404 for missing
                taken = True
        if not (avail or taken):
            state = f"unknown (HTTP {code})"
        else:
            state = "AVAILABLE" if avail else "taken"
        return {"type": "social", "target": f"{platform}: {url}", "available": avail if (avail or taken) else None,
                "detail": state}
    except requests.RequestException as e:
        return {"type": "social", "target": f"{platform}: {url}", "available": None,
                "detail": f"err: {str(e)[:80]}"}


def scan_name(name, tlds):
    results = []
    # domains
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(check_domain, name, t): t for t in tlds}
        for f in concurrent.futures.as_completed(futs):
            results.append(f.result())
    # socials
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        futs = {ex.submit(check_social, p, u.format(name=quote(name, safe=""))): p for p, u in SOCIALS.items()}
        for f in concurrent.futures.as_completed(futs):
            results.append(f.result())
    return results


def render(name, results, as_json):
    if as_json:
        print(json.dumps({"name": name, "results": results}, indent=2))
        return
    print(f"\n=== {name} ===")
    print(f"{'KIND':8} {'TARGET':46} {'STATUS'}")
    print("-" * 90)
    for r in sorted(results, key=lambda x: (x["type"], x["target"])):
        status = "FREE" if r["available"] is True else ("TAKEN" if r["available"] is False else "?")
        print(f"{r['type']:8} {r['target'][:46]:46} {status:6}  {r['detail']}")


def main():
    ap = argparse.ArgumentParser(description="Brand availability scanner")
    ap.add_argument("names", nargs="+", help="brand name(s) to check")
    ap.add_argument("--tlds", default=",".join(DEFAULT_TLDS), help="comma list of TLDs")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()
    tlds = [t.strip().lstrip(".") for t in args.tlds.split(",") if t.strip()]
    for name in args.names:
        res = scan_name(name, tlds)
        render(name, res, args.json)


if __name__ == "__main__":
    main()
