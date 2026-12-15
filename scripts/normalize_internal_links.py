#!/usr/bin/env python3
"""Point internal links straight at their final destination.

Reads _redirects and rewrites, in every live HTML page, any <a>/<link> href
(and JSON-LD "item"/"url" value) whose path is an exact redirect source so it
targets the final URL instead, removing the extra redirect hop for users and
crawlers. Pages that are themselves redirected sources are left alone.
Query strings and #fragments are preserved. Idempotent.

    python3 scripts/normalize_internal_links.py          # rewrite
    python3 scripts/normalize_internal_links.py --check  # report only, exit 1 if any
"""
import glob
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parent.parent
ORIGIN = "https://www.koonafa.com"
HOSTS = {"www.koonafa.com", "koonafa.com"}


def load_redirects():
    rules = {}
    for line in (ROOT / "_redirects").read_text(encoding="utf-8").splitlines():
        s = line.strip()
        if s and not s.startswith("#"):
            src, dest, _ = s.split()
            rules[src] = dest
    return rules


def final_target(path, rules):
    seen = set()
    dest = rules[path]
    while True:
        p = urlparse(dest)
        nxt = p.path if p.netloc in ("", "www.koonafa.com") else None
        if nxt in rules and nxt not in seen:
            seen.add(nxt)
            dest = rules[nxt]
        else:
            return dest


def page_path(file):
    return "/" + file[:-10] if file.endswith("index.html") else "/" + file[:-5]


def rewrite(value, rules):
    """Return the new href value, or None if it needs no change."""
    split = re.match(r"([^#?]*)([#?].*)?$", value)
    base, tail = split.group(1), split.group(2) or ""
    parsed = urlparse(base)
    if parsed.netloc and parsed.netloc not in HOSTS:
        return None
    path = parsed.path if parsed.netloc else base
    if not path.startswith("/") or path not in rules:
        return None
    dest = final_target(path, rules)
    if dest.startswith(ORIGIN):
        dest = dest[len(ORIGIN):] or "/"
    if parsed.netloc:  # keep absolute links absolute
        dest = ORIGIN + dest if dest.startswith("/") else dest
    return dest + tail


HREF = re.compile(r'(<(?:a|link)\b[^>]*?\bhref=")([^"]+)(")')
LD = re.compile(r'("(?:item|url)": ")(https://(?:www\.)?koonafa\.com[^"]*)(")')


def main():
    check = "--check" in sys.argv
    rules = load_redirects()
    changed = links = 0
    for file in glob.glob("**/*.html", recursive=True):
        if file.startswith(("node_modules/", ".git/")):
            continue
        own = page_path(file)
        if own in rules or own.rstrip("/") in rules:
            continue  # retired source page, never served
        path = ROOT / file
        text = path.read_text(encoding="utf-8", errors="ignore")
        n = 0

        def sub(m):
            nonlocal n
            if 'rel="canonical"' in m.group(0) or "canonical" in m.group(1):
                return m.group(0)
            new = rewrite(m.group(2), rules)
            if new is None or new == m.group(2):
                return m.group(0)
            n += 1
            return m.group(1) + new + m.group(3)

        out = HREF.sub(sub, text)
        out = LD.sub(sub, out)
        if n:
            links += n
            changed += 1
            if not check:
                path.write_text(out, encoding="utf-8")
    print(f"{'would rewrite' if check else 'rewrote'} {links} links in {changed} files")
    if check and links:
        sys.exit(1)


if __name__ == "__main__":
    main()
