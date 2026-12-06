#!/usr/bin/env python3
"""Brand availability scanner.

CLI:
    python3 brand_scan.py mybrand
    python3 brand_scan.py mybrand altname --tlds com,dev,io --json

Web GUI:
    python3 brand_scan.py --web            # http://127.0.0.1:8787
    python3 brand_scan.py --web --port 9000
"""
import argparse
import concurrent.futures
import http.server
import json
import os
import socket
import subprocess
import sys
import threading
import time
import webbrowser
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import requests

UA = ("Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/126.0.0.0 Safari/537.36")
TIMEOUT = 12

DEFAULT_TLDS = ["com", "net", "org", "io", "dev", "app", "co", "me", "xyz", "tech", "ai", "gg", "sh"]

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
    try:
        socket.gethostbyname(fqdn)
        dns = "resolves"
    except socket.gaierror:
        dns = "no DNS"
    except Exception as e:
        dns = f"dns err: {e}"
    whois_state = "unknown"
    try:
        out = subprocess.run(["whois", fqdn], capture_output=True, text=True, timeout=20)
        txt = (out.stdout + out.stderr).lower()
        if any(k in txt for k in ("no match", "not found", "no data found", "available", "no entries found")):
            whois_state = "AVAILABLE"
        elif any(k in txt for k in ("registrar:", "creation date", "domain name:", "updated date")):
            whois_state = "taken"
        else:
            whois_state = "unknown"
    except FileNotFoundError:
        whois_state = "no-whois-cli"
    except Exception as e:
        whois_state = f"err: {str(e)[:60]}"
    available = whois_state == "AVAILABLE"
    # if whois inconclusive but DNS resolves, treat as taken
    if whois_state in ("unknown", "no-whois-cli") and dns == "resolves":
        available = False
    return {"kind": "domain", "target": fqdn, "available": available,
            "detail": f"DNS: {dns}; whois: {whois_state}"}


def check_social(platform, url):
    try:
        r = session.get(url, timeout=TIMEOUT, allow_redirects=True)
        code = r.status_code
        text = r.text.lower()[:3000]
        avail = False
        taken = False
        if platform.startswith("Discord"):
            if code == 404:
                avail = True
            elif code == 200:
                taken = True
        elif platform in ("GitHub",):
            if code == 404:
                avail = True
            elif code == 200 and "not found" not in text:
                taken = True
        elif platform == "Instagram":
            if code == 404 or "sorry, this page isn't available" in text or "page not found" in text:
                avail = True
            elif code == 200:
                taken = True
        elif platform.startswith("Reddit"):
            if code == 404 or "page not found" in text or "nobody on reddit" in text or "community not found" in text:
                avail = True
            elif code == 200:
                taken = True
        elif platform in ("npm", "PyPI"):
            if code == 404:
                avail = True
            elif code == 200:
                taken = True
        elif platform == "Bluesky":
            if code == 404 or "not found" in text:
                avail = True
            elif code == 200:
                taken = True
        else:
            if code == 404:
                avail = True
            elif code in (200, 301, 302):
                taken = True
        if not (avail or taken):
            state = f"unknown (HTTP {code})"
            available = None
        else:
            state = "AVAILABLE" if avail else "taken"
            available = avail
        return {"kind": "social", "target": f"{platform}", "url": url, "available": available,
                "detail": state}
    except requests.RequestException as e:
        return {"kind": "social", "target": platform, "url": url, "available": None,
                "detail": f"err: {str(e)[:80]}"}


def scan_name(name, tlds, platforms=None):
    name = name.strip().lstrip("@")
    if platforms is None:
        platforms = list(SOCIALS.keys())
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        futs = [ex.submit(check_domain, name, t) for t in tlds]
        for f in concurrent.futures.as_completed(futs):
            results.append(f.result())
    with concurrent.futures.ThreadPoolExecutor(max_workers=10) as ex:
        futs = [ex.submit(check_social, p, SOCIALS[p].format(name=_quote(name))) for p in platforms if p in SOCIALS]
        for f in concurrent.futures.as_completed(futs):
            results.append(f.result())
    free = sum(1 for r in results if r["available"] is True)
    taken = sum(1 for r in results if r["available"] is False)
    unknown = sum(1 for r in results if r["available"] is None)
    return {"name": name, "tlds": tlds, "platforms": platforms,
            "results": results, "summary": {"free": free, "taken": taken, "unknown": unknown}}


def _quote(name):
    from urllib.parse import quote
    return quote(name, safe="")


def render_cli(name, data):
    print(f"\n=== {name} ===")
    print(f"{'KIND':8} {'TARGET':34} {'STATUS':8} DETAIL")
    print("-" * 90)
    for r in sorted(data["results"], key=lambda x: (x["kind"], x["target"])):
        status = "FREE" if r["available"] is True else ("TAKEN" if r["available"] is False else "?")
        tgt = r["target"]
        if r["kind"] == "social":
            tgt = f"{r['target']}"
        print(f"{r['kind']:8} {tgt[:34]:34} {status:8} {r['detail']}")
    s = data["summary"]
    print(f"\nSummary: {s['free']} free, {s['taken']} taken, {s['unknown']} unknown")


def main_cli(args):
    tlds = [t.strip().lstrip(".") for t in args.tlds.split(",") if t.strip()]
    platforms = None
    if args.platforms:
        platforms = [p.strip() for p in args.platforms.split(",") if p.strip()]
    out = []
    for name in args.names:
        data = scan_name(name, tlds, platforms)
        out.append(data)
        if args.json:
            continue
        render_cli(name, data)
    if args.json:
        print(json.dumps(out if len(out) > 1 else out[0], indent=2))


# ---------- Web GUI ----------

WEB_DIR = Path(__file__).resolve().parent / "web"


class Handler(http.server.BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def _send(self, code, body, ctype="application/json"):
        b = body.encode() if isinstance(body, str) else body
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(b)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(b)

    def do_OPTIONS(self):
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        path = urlparse(self.path).path
        if path == "/" or path == "/index.html":
            f = WEB_DIR / "index.html"
            if f.exists():
                self._send(200, f.read_bytes(), "text/html; charset=utf-8")
            else:
                self._send(404, "index.html missing", "text/plain")
            return
        self._send(404, "not found", "text/plain")

    def do_POST(self):
        path = urlparse(self.path).path
        if path == "/api/scan":
            length = int(self.headers.get("Content-Length", 0))
            raw = self.rfile.read(length) if length else b"{}"
            try:
                payload = json.loads(raw or b"{}")
            except Exception:
                self._send(400, json.dumps({"error": "bad json"}))
                return
            names = payload.get("names") or []
            if isinstance(names, str):
                names = [n for n in names.split() if n]
            tlds = payload.get("tlds") or DEFAULT_TLDS
            if isinstance(tlds, str):
                tlds = [t.strip().lstrip(".") for t in tlds.split(",") if t.strip()]
            platforms = payload.get("platforms")
            results = []
            for n in names:
                results.append(scan_name(n, tlds, platforms))
            self._send(200, json.dumps({"results": results}))
            return
        self._send(404, json.dumps({"error": "not found"}))

    def log_message(self, *a):
        pass


def run_web(host, port, open_browser=True):
    srv = http.server.ThreadingHTTPServer((host, port), Handler)
    url = f"http://{host}:{port}"
    print(f"brand-scan web GUI: {url}  (Ctrl+C to stop)")
    if open_browser:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        srv.serve_forever()
    except KeyboardInterrupt:
        print("\nstopped")
    finally:
        srv.server_close()


def main():
    ap = argparse.ArgumentParser(description="Brand availability scanner")
    ap.add_argument("names", nargs="*", help="brand name(s) to check")
    ap.add_argument("--tlds", default=",".join(DEFAULT_TLDS), help="comma list of TLDs")
    ap.add_argument("--platforms", default=None, help="comma list of platforms")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--web", action="store_true", help="launch web GUI")
    ap.add_argument("--host", default="127.0.0.1")
    ap.add_argument("--port", type=int, default=8787)
    ap.add_argument("--no-open", action="store_true")
    args = ap.parse_args()

    if args.web:
        run_web(args.host, args.port, open_browser=not args.no_open)
        return

    if not args.names:
        ap.error("provide at least one name, or use --web")
    main_cli(args)


if __name__ == "__main__":
    main()
