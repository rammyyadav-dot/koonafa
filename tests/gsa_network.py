"""Validate the GSA migration contract from deployed static files."""
from collections import deque
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit
from xml.etree import ElementTree

ROOT = Path(__file__).resolve().parents[1]
HOST = "https://www.koonafa.com"
HUB = "/gsa/"


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.canonical = []
        self.alternates = {}
        self.links = set()
        self.title = ""
        self.in_title = False
        self.noindex = False
        self.h1 = 0
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "title":
            self.in_title = True
        if tag == "h1":
            self.h1 += 1
        if tag == "a" and "href" in attrs:
            url = urlsplit(attrs["href"])
            if url.netloc in {"", urlsplit(HOST).netloc}:
                self.links.add(url.path)
        if tag == "meta" and attrs.get("name") == "robots":
            self.noindex |= "noindex" in attrs.get("content", "")
        if tag == "link" and attrs.get("rel") == "canonical":
            self.canonical.append(attrs["href"])
        if tag == "link" and attrs.get("rel") == "alternate" and "hreflang" in attrs:
            self.alternates[attrs["hreflang"]] = attrs["href"]

    def handle_endtag(self, tag):
        if tag == "title":
            self.in_title = False

    def handle_data(self, data):
        if self.in_title:
            self.title += data


def locations(path):
    return [urlsplit(node.text).path for node in ElementTree.parse(path).findall(".//{*}loc")]


def run():
    paths = locations(ROOT / "sitemap-gsa.xml")
    assert len(paths) == len(set(paths))
    routes = set(paths)
    legacy = locations(ROOT / "sitemap.xml")
    assert not routes.intersection(legacy)
    assert "/sitemap-gsa.xml" in locations(ROOT / "sitemap-index.xml")
    rules = {}
    for line in (ROOT / "_redirects").read_text().splitlines():
        parts = line.split()
        if len(parts) == 3 and parts[2] == "301":
            source, target, _ = parts
            assert source not in rules, source
            rules[source] = target
    assert len(rules) <= 2000
    assert rules["/GSA"] == HUB and rules["/gsa"] == HUB
    pages = {}
    titles = set()
    for route in routes:
        html = (ROOT / route.strip("/") / "index.html").read_text(encoding="utf-8")
        page = Page(html)
        assert route == route.lower() and route.endswith("/") and route not in rules, route
        assert page.canonical == [HOST + route] and page.h1 == 1 and not page.noindex, route
        assert page.title.lower() not in titles, (route, page.title)
        titles.add(page.title.lower())
        assert '"BreadcrumbList"' in html and 'aria-label="GSA breadcrumb"' in html, route
        assert rules[route.rstrip("/")] == route and rules[route + "index.html"] == route
        pages[route] = page
    for source, target in rules.items():
        if target in routes:
            assert source not in legacy and target not in rules, (source, target)
    for route in routes:
        if pages[route].alternates:
            for target in pages[route].alternates.values():
                assert pages[urlsplit(target).path].alternates == pages[route].alternates, route
    pages["/"] = Page((ROOT / "index.html").read_text(encoding="utf-8"))
    distances = {"/": 0}
    queue = deque(["/"])
    while queue:
        source = queue.popleft()
        for target in pages[source].links.intersection(routes) - distances.keys():
            distances[target] = distances[source] + 1
            queue.append(target)
    assert routes <= distances.keys() and max(distances.values()) <= 3
    print(f"PASS {len(routes)} canonical pages, one-hop redirects, reciprocal hreflang and three-click discovery")


if __name__ == "__main__":
    run()
