#!/usr/bin/env python3
"""Non-visual SEO, AEO and ecosystem contract checks. No site files are rewritten."""
from __future__ import annotations

import json
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlparse
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "ecosystem.json"
SITEMAP = ROOT / "sitemap.xml"

class Meta(HTMLParser):
    def __init__(self):
        super().__init__()
        self.canonical = []
        self.robots = ""
        self.description = ""
        self.h1 = 0
        self.title = 0
        self.links = []

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if tag == "link" and data.get("rel", "").lower() == "canonical":
            self.canonical.append(data.get("href", ""))
        if tag == "meta" and data.get("name", "").lower() == "robots":
            self.robots = data.get("content", "")
        if tag == "meta" and data.get("name", "").lower() == "description":
            self.description = data.get("content", "")
        if tag == "a" and data.get("href"):
            self.links.append(data["href"])
        if tag == "h1":
            self.h1 += 1
        if tag == "title":
            self.title += 1

def sitemap_page(url):
    path = urlparse(url).path.lstrip("/")
    if not path or path.endswith("/"):
        return ROOT / path / "index.html"
    return ROOT / (path + ".html")


def check_redirects(urls, errors):
    origin = "https://www.koonafa.com/"
    redirects = {}
    for line in (ROOT / "_redirects").read_text().splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        source, destination, _ = line.split()
        source = urljoin(origin, source)
        if source in redirects:
            errors.append(f"{source}: duplicate redirect source")
        redirects[source] = urljoin(origin, destination)

    for source, destination in redirects.items():
        if destination in redirects:
            errors.append(f"{source}: redirect chain or loop via {destination}")
        elif destination not in urls:
            errors.append(f"{source}: redirect destination is outside the canonical sitemap: {destination}")
    return redirects


def check_sitemap_pages(urls, errors, warnings):
    incoming = set()
    redirects = check_redirects(urls, errors)
    for url in sorted(urls):
        parsed = urlparse(url)
        if parsed.scheme != "https" or parsed.netloc != "www.koonafa.com" or parsed.query or parsed.fragment:
            errors.append(f"{url}: expected a clean HTTPS www sitemap URL")
            continue
        if url in redirects:
            errors.append(f"{url}: sitemap URL is explicitly redirected")
        file = sitemap_page(url)
        if not file.is_file():
            errors.append(f"{url}: missing source file {file.relative_to(ROOT)}")
            continue
        page = Meta()
        page.feed(file.read_text(encoding="utf-8"))
        if page.canonical != [url]:
            errors.append(f"{url}: expected one self-referencing canonical, found {page.canonical}")
        if "noindex" in page.robots.lower():
            errors.append(f"{url}: sitemap page is noindex")
        if page.title != 1 or page.h1 != 1 or not page.description.strip():
            warnings.append(f"{url}: review title, description or H1")
        for link in page.links:
            target = urljoin(url, link).split("#", 1)[0]
            if target != url and target in urls:
                incoming.add(target)
    for url in sorted(urls - incoming - {"https://www.koonafa.com/"}):
        warnings.append(f"{url}: no link from another sitemap page")


def sitemap_urls(paths):
    pending = set(paths)
    visited = set()
    urls = []
    while pending:
        path = pending.pop()
        visited.add(path)
        document = ET.parse(path).getroot()
        kind = document.tag.rsplit("}", 1)[-1]
        if kind == "urlset":
            urls.extend(node.text.strip() for node in document.findall("{*}url/{*}loc") if node.text)
        elif kind == "sitemapindex":
            for node in document.findall("{*}sitemap/{*}loc"):
                address = urlparse((node.text or "").strip())
                child = (ROOT / address.path.lstrip("/")).resolve()
                if (address.scheme != "https" or address.netloc != "www.koonafa.com"
                        or address.query or address.fragment or not child.is_relative_to(ROOT)):
                    raise ValueError(f"Invalid sitemap index entry: {node.text}")
                if child not in visited:
                    pending.add(child)
        else:
            raise ValueError(f"Unexpected sitemap root in {path.relative_to(ROOT)}: {kind}")
    return urls


def check():
    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    errors, warnings = [], []
    try:
        sitemap_paths = {SITEMAP, *(ROOT / site["sitemap"] for site in config["sites"] if "sitemap" in site)}
        for line in (ROOT / "robots.txt").read_text().splitlines():
            if line.lower().startswith("sitemap:"):
                advertised = urlparse(line.split(":", 1)[1].strip())
                if advertised.netloc == "www.koonafa.com":
                    sitemap_paths.add(ROOT / advertised.path.lstrip("/"))
        sitemap = sitemap_urls(sitemap_paths)
    except (ET.ParseError, OSError, ValueError) as exc:
        return [f"Invalid sitemap: {exc}"], []
    if len(sitemap) != len(set(sitemap)):
        errors.append("Duplicate URLs in sitemap")
    sitemap_set = set(sitemap)
    check_sitemap_pages(sitemap_set, errors, warnings)
    redirects = check_redirects(sitemap_set, [])
    if len(config["sites"]) != len({site["path"] for site in config["sites"]}):
        errors.append("Duplicate site routes in ecosystem manifest")
    seen_cluster_pages = {}
    for cluster in config["clusters"]:
        if not cluster["existing_pages"]:
            errors.append(f"Empty content cluster: {cluster['id']}")
        for page in cluster["existing_pages"]:
            if page in seen_cluster_pages:
                errors.append(f"Cluster page duplicated: {page}")
            seen_cluster_pages[page] = cluster["id"]
            if not page.startswith("gsa/") or not (ROOT / page).is_file():
                errors.append(f"Missing or unexpected cluster page: {page}")
    required = [site["entry"] for site in config["sites"]]
    for path in required + list(seen_cluster_pages):
        file = ROOT / path
        if not file.is_file():
            errors.append(f"Missing HTML source: {path}")
            continue
        parser = Meta()
        parser.feed(file.read_text(encoding="utf-8"))
        if len(parser.canonical) != 1:
            errors.append(f"{path}: expected exactly one canonical, found {len(parser.canonical)}")
            continue
        canonical = parser.canonical[0]
        parsed = urlparse(canonical)
        if parsed.scheme != "https" or parsed.netloc not in ("koonafa.com", "www.koonafa.com"):
            errors.append(f"{path}: unexpected canonical domain {canonical}")
        if parser.title != 1 or parser.h1 != 1:
            errors.append(f"{path}: expected one title and one H1; got {parser.title}, {parser.h1}")
        if not parser.description.strip():
            warnings.append(f"{path}: missing meta description")
        if "noindex" in parser.robots.lower():
            warnings.append(f"{path}: page is noindex")
        elif canonical not in sitemap_set and redirects.get(canonical) not in sitemap_set:
            errors.append(f"{path}: canonical missing from sitemap: {canonical}")
    for url in sitemap:
        parsed = urlparse(url)
        if parsed.scheme != "https" or parsed.hostname not in ("koonafa.com", "www.koonafa.com"):
            errors.append(f"Sitemap URL is outside Koonafa: {url}")
    if len(sitemap) < 100:
        warnings.append(f"Unexpectedly small sitemap ({len(sitemap)} URLs)")
    return errors, warnings

if __name__ == "__main__":
    errors, warnings = check()
    for w in warnings:
        print("WARN:", w)
    for e in errors:
        print("FAIL:", e)
    print(f"Ecosystem manifest: {len(json.loads(CONFIG.read_text())['sites'])} journeys; 5 curated SEO clusters")
    if errors:
        sys.exit(1)
    print("PASS: canonical, sitemap, metadata and content-cluster contract")
