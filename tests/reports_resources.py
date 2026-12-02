"""Validate the Reports & Resources hub: 100 pages, 6 topic hubs, metadata, schema, sitemap and nav links.
Run: python3 tests/reports_resources.py
"""
from pathlib import Path
import json, re
import xml.etree.ElementTree as ET
from html.parser import HTMLParser

R = Path(__file__).resolve().parents[1]
cfg = json.loads((R / "config/reports-resources-topics.json").read_text())
sitemap = {x.text for x in ET.parse(R / "sitemap-reports-resources.xml").findall(".//{*}loc")}
HOST = "https://www.koonafa.com"


class P(HTMLParser):
    def __init__(s):
        super().__init__(); s.h1 = s.title = 0; s.canon = []; s.desc = []; s.links = []; s.ld = []; s._ld = False
    def handle_starttag(s, tag, a):
        a = dict(a)
        if tag == "h1": s.h1 += 1
        if tag == "title": s.title += 1
        if tag == "link" and a.get("rel") == "canonical": s.canon.append(a["href"])
        if tag == "meta" and a.get("name") == "description": s.desc.append(a["content"])
        if tag == "a": s.links.append(a.get("href"))
        if tag == "script" and a.get("type") == "application/ld+json": s._ld = True
    def handle_data(s, d):
        if s._ld: s.ld.append(d); s._ld = False


def check(path, url):
    assert path.is_file(), path
    html = path.read_text(encoding="utf-8")
    p = P(); p.feed(html)
    assert p.h1 == 1 and p.title == 1, (path, p.h1, p.title)
    assert p.canon == [url], (path, p.canon)
    assert len(p.desc) == 1 and 60 <= len(p.desc[0]) <= 160, (path, len(p.desc[0]))
    assert len(p.ld) == 1, path
    graph = json.loads(p.ld[0])["@graph"]
    assert url in sitemap, url
    assert "MSV" not in html and "search volume" not in html.lower(), path
    assert "SHARED GLOBAL FOOTER START" in html, path
    return p, graph, html


hub, g, _ = check(R / "reports-and-resources/index.html", f"{HOST}/reports-and-resources/")
assert any(x["@type"] == "ItemList" and x["numberOfItems"] == 100 for x in g)
assert len(cfg["pages"]) == 100 and len(cfg["clusters"]) == 6
titles, descs, slugs = set(), set(), set()
for c in cfg["clusters"]:
    hp, _, _ = check(R / f"reports-and-resources/{c['id']}/index.html", f"{HOST}/reports-and-resources/{c['id']}/")
    assert f"/reports-and-resources/{c['id']}/" in hub.links, c["id"]
for e in cfg["pages"]:
    url = f"{HOST}{e['path']}"
    p, graph, html = check(R / e["path"].strip("/") / "index.html", url)
    types = {x["@type"] for x in graph}
    assert {"Article", "FAQPage", "BreadcrumbList"} <= types, (url, types)
    faq = next(x for x in graph if x["@type"] == "FAQPage")
    assert len(faq["mainEntity"]) == 4, url
    assert len(e["title"]) <= 60 and e["title"] not in titles, e["title"]
    assert p.desc[0] not in descs, url
    assert e["slug"] not in slugs
    titles.add(e["title"]); descs.add(p.desc[0]); slugs.add(e["slug"])
    assert e["path"] in hub.links, e["path"]
    assert "/reports-and-resources/" in p.links and "mailto:" in html
assert len(titles) == 100

fp, fg, fh = check(R / "reports-and-resources/dubai-tourism-hospitality-forecast-2027/index.html", f"{HOST}/reports-and-resources/dubai-tourism-hospitality-forecast-2027/")
assert {"Article", "FAQPage", "BreadcrumbList"} <= {x["@type"] for x in fg}
assert "/reports-and-resources/dubai-tourism-hospitality-forecast-2027/" in hub.links
assert "15%" not in fh and "Koonafa scenario" in fh

# nav: the tab exists in every primary template
for f in ["index.html", "global.html", "GlobalHospitalitymarketing.html", "About.html", "DMC.html", "GSA.html", "india.html",
          "global/UAE/dubai/index.html", "global/UAE/abu-dhabi/index.html", "nav.js"]:
    assert "reports-and-resources" in (R / f).read_text(encoding="utf-8"), f
missing = [str(p.relative_to(R)) for p in R.rglob("*.html")
           if p.relative_to(R).parts[0] not in (".git", "reports-and-resources")
           and re.search(r'class="(primary-nav|nav|about-nav|topnav)"', p.read_text(encoding="utf-8"))
           and "reports-and-resources" not in p.read_text(encoding="utf-8")]
assert not missing, missing
assert "sitemap-reports-resources.xml" in (R / "robots.txt").read_text()
print("PASS 100 report pages, 6 topic hubs, hub, schema, sitemap and nav coverage")
