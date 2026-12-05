"""Build the UAE GSA directory, enrich established canonical pages, and add RAK topics."""
import csv
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://www.koonafa.com"
UAE = "/global/UAE/"
DIRECTORY = UAE + "gsa/"
FOOTER = (ROOT / "components/global-footer.template").read_text()
CITIES = {"D": ("Dubai", "dubai"), "A": ("Abu Dhabi", "abu-dhabi"), "R": ("Ras Al Khaimah", "ras-al-khaimah")}
SOURCES = {
    "D": ("Dubai Department of Economy and Tourism", "https://www.visitdubai.com/en/"),
    "A": ("Experience Abu Dhabi", "https://visitabudhabi.ae/en"),
    "R": ("Visit Ras Al Khaimah", "https://visitrasalkhaimah.com/"),
}

def slug(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")

def load():
    data = json.loads((ROOT / "config/dubai-seo-topics.json").read_text())
    dubai = {str(p["number"]): (g["id"], p) for g in data["groups"] for p in g["pages"]}
    with (ROOT / "config/abu-dhabi-search-map.tsv").open() as f:
        abu_dhabi = {p["slug"]: p for p in csv.DictReader(f, delimiter="\t")}
    dubai_guides = {"18", "22", "23", "84", "98"}
    rows = []
    for line in (ROOT / "config/uae-gsa-editorial.txt").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        code, *fields = line.split("|")
        city = code[0]
        _, market = CITIES[city]
        if city == "D":
            group, data = dubai[code[1:]]
            title, tagline, checkpoint = fields
            intent = "Commercial" if code[1:] in dubai_guides else "Transactional"
            format_ = "Buyer Guide" if intent == "Commercial" else "Service Page"
            keyword = data["keyword"]
            path = f'{UAE}{market}/services/{group}/{data["slug"]}/'
            # Store the established keyword and use a Dubai-specific checkpoint.
            aliases = {"D2": "general sales agent Dubai; GSA company Dubai; Dubai GSA agency",
                       "D15": "Dubai DMC sales representation; outsourced DMC sales Dubai",
                       "D4": "Dubai tourism board GSA; tourism authority representation GCC"}.get(code, "")
        elif city == "A":
            data = abu_dhabi[code[1:]]
            title, checkpoint = fields
            title = title or data["title"]
            tagline = data["tagline"]
            keyword, intent, format_, aliases = (data[k] for k in ("keyword", "intent", "format", "variants"))
            path = f'{UAE}{market}/{data["slug"]}/'
        else:
            title = code[1:]
            tagline, short, lead, scope, checkpoint = fields
            intent, format_ = {"T": ("Transactional", "Service Page"), "C": ("Commercial", "Buyer Guide"),
                               "I": ("Informational", "Checklist")}[short]
            keyword = title
            aliases = {
                "Ras Al Khaimah GSA Representation": "GSA company Ras Al Khaimah; general sales agent RAK; RAK GSA representation",
                "Resort Representation Ras Al Khaimah": "Ras Al Khaimah resort sales representation; RAK resort representation",
                "DMC Representation Ras Al Khaimah": "RAK DMC sales representation; DMC sales agent Ras Al Khaimah",
                "MICE Representation Ras Al Khaimah": "RAK MICE representation; Ras Al Khaimah MICE sales agent",
            }.get(title, "")
            path = f"{UAE}{market}/services/{slug(title)}/"
        row = dict(city=city, title=title, tagline=tagline, intent=intent,
                   format=format_, keyword=keyword, aliases=aliases, path=path, checkpoint=checkpoint)
        if city == "R":
            row.update(lead=lead, scope=scope)
        rows.append(row)
    assert len(rows) == len({r["path"] for r in rows}) == len({slug(r["keyword"]) for r in rows}) == 100
    claimed = {}
    for row in rows:
        for term in [row["keyword"], *row["aliases"].split(";")]:
            key = slug(term)
            if key:
                assert claimed.setdefault(key, row["path"]) == row["path"], term
        assert len(row["title"]) < 60 and len(row["tagline"].split()) < 12, row
    return rows

def link(label, url):
    return f'<a href="{escape(url, quote=True)}">{escape(label)}</a>'

def links(items):
    return "<ul>" + "".join(f"<li>{link(*item)}</li>" for item in items) + "</ul>"

def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")

def update_block(document, name, content, anchor):
    start, end = f"<!-- {name} START -->", f"<!-- {name} END -->"
    block = f"{start}\n{content}\n{end}\n"
    if start in document:
        return re.sub(re.escape(start) + r".*?" + re.escape(end) + r"\n?", lambda _: block, document, count=1, flags=re.S)
    assert anchor in document
    return document.replace(anchor, block + anchor, 1)

def local_section(row):
    name, market = CITIES[row["city"]]
    source = SOURCES[row["city"]]
    return f"""<section class="section gsa-local" aria-labelledby="gsa-local-heading"><div class="wrap shell">
<h2 id="gsa-local-heading">A buyer checkpoint for {escape(name)}</h2>
<p>{escape(row["checkpoint"])}</p>
<p>{link(*source)} · {link(name + " GSA directory", DIRECTORY + "#" + market)}</p></div></section>"""

def existing_page(document, row):
    title = escape(row["title"])
    document, n = re.subn(r"<title>.*?</title>", lambda _: "<title>" + title + "</title>", document, count=1, flags=re.S)
    assert n == 1
    document, n = re.subn(r'(<meta (?:property|name)="(?:og:title|twitter:title)" content=")[^"]*(">)',
                          lambda m: m[1] + title + m[2], document)
    assert n >= 1, row["path"]
    document, n = re.subn(r'(<p class="(?:punch|hero-tag)">).*?(</p>)',
                          lambda m: m[1] + escape(row["tagline"]) + m[2], document, count=1, flags=re.S)
    assert n == 1, row["path"]
    return update_block(document, "UAE GSA LOCAL BUYER CHECKPOINT", local_section(row), "</main>")

def page(title, subtitle, path, description, content, hero=True):
    canonical = BASE + path
    label = "Ras Al Khaimah" if hero else "UAE Markets"
    parent = UAE + "ras-al-khaimah/" if hero else UAE
    breadcrumbs = [("Global", "/global"), (label, parent), (title, path)]
    breadcrumb_links = ' <span aria-hidden="true">/</span> '.join(link(n, u) for n, u in breadcrumbs[:-1])
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebPage", "name": title, "description": description, "url": canonical,
         "inLanguage": "en", "breadcrumb": {"@id": canonical + "#breadcrumbs"}},
        {"@type": "BreadcrumbList", "@id": canonical + "#breadcrumbs",
         "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": BASE + u}
                             for i, (n, u) in enumerate(breadcrumbs, 1)]}]}
    image = "/global/hotel-distribution/media/hotel-900.webp" if hero else "/global/hotel-distribution/media/portfolio-900.webp"
    action = ("#contact", "Discuss your brief") if hero else ("#markets", "Explore GSA services")
    return f"""<!doctype html>
<!-- Generated by scripts/build_uae_gsa.py -->
<html lang="en"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(description, quote=True)}">
<meta name="robots" content="index,follow,max-image-preview:large"><meta name="geo.region" content="AE">
<link rel="canonical" href="{canonical}"><link rel="icon" href="/favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website"><meta property="og:site_name" content="Koonafa Global">
<meta property="og:title" content="{escape(title, quote=True)}"><meta property="og:url" content="{canonical}">
<meta property="og:description" content="{escape(description, quote=True)}"><meta property="og:image" content="{BASE}{image}">
<link rel="stylesheet" href="/global/hotel-distribution/distribution.css">
<link rel="stylesheet" href="{DIRECTORY}gsa.css"><link rel="stylesheet" href="/global-footer.css">
<script type="application/ld+json">{json.dumps(schema).replace("<", chr(92) + "u003c")}</script>
</head><body><a href="#main" class="skip">Skip to content</a>
<header class="mast"><div class="wrap"><a href="/global" class="wordmark">KOONAFA</a><nav aria-label="Primary">
{link("India GSA", "/GSA")}{link("UAE Markets", UAE)}{link("UAE GSA", DIRECTORY)}
</nav></div></header>
<nav class="breadcrumbs" aria-label="Breadcrumb"><div class="wrap">{breadcrumb_links} <span aria-hidden="true">/</span> <span aria-current="page">{escape(title)}</span></div></nav>
<main id="main"><section class="hero" aria-labelledby="page-title"><div class="wrap hero-layout">
<div><h1 id="page-title">{escape(title)}</h1><p class="gsa-tagline">{escape(subtitle)}</p>
<a href="{action[0]}" class="button">{action[1]}</a></div>
<img src="{image}" srcset="{image.replace("-900", "-480")} 480w, {image} 900w" sizes="(max-width:740px) calc(100vw - 40px), 550px" width="900" height="540" alt="" fetchpriority="high">
</div></section>{content}</main>{FOOTER}</body></html>"""

def rak_page(row, rows):
    same_city = [r for r in rows if r["city"] == "R" and r["intent"] == row["intent"]]
    index = same_city.index(row)
    neighbors = [same_city[(index + i) % len(same_city)] for i in range(1, min(4, len(same_city)))]
    related = links([(r["title"], r["path"]) for r in neighbors] +
                    [("Ras Al Khaimah GSA services", DIRECTORY + "#ras-al-khaimah"), SOURCES["R"]])
    subject = quote(row["title"] + " enquiry")
    message = quote("Hello Koonafa Global, I would like to discuss " + row["title"] + ".")
    content = f"""<div class="wrap content"><article>
<h2>Who this is for</h2><p>{escape(row["lead"])}</p>
<h2>What to prepare</h2><p>{escape(row["scope"])}</p>
<h2>How to evaluate the result</h2><p>{escape(row["checkpoint"])}</p>
</article><aside class="related" aria-labelledby="related-title"><h2 id="related-title">Related resources</h2>{related}</aside></div>
<section class="inquiry" id="contact"><div class="wrap"><h2>Discuss a Ras Al Khaimah brief</h2>
<p>Share your product, priority buyers, target booking dates and current distribution setup.</p>
<div class="actions"><a class="button dark" href="https://wa.me/919172712982?text={message}">Ask on WhatsApp</a>
<a class="button" href="mailto:Hello@koonafa.com?subject={subject}">Email Koonafa</a></div></div></section>"""
    return page(row["title"], row["tagline"], row["path"], row["lead"].split(". ")[0].rstrip(".") + ".", content)

def directory(rows):
    sections = []
    for city, (name, market) in CITIES.items():
        listing = links([(r["title"], r["path"]) for r in rows if r["city"] == city])
        sections.append(f'<section class="gsa-market" id="{market}"><h2>{name}</h2>{listing}</section>')
    cities = links([(n, "#" + m) for n, m in CITIES.values()])
    intro = """<p>Koonafa Global works with hospitality and travel principals who need local trade coverage, partner development or a focused route to market. Start with your emirate and find the mandate or buyer guide that fits your brief.</p>"""
    intro += """<p>Bring the market, buyer segments, account exclusions and launch dates you already know. For sales representation, define who controls contracting, booking fulfilment, service recovery and commercial reporting before launch.</p>"""
    return page("UAE GSA & Travel Trade Representation", "Find the right UAE market for your travel brand", DIRECTORY,
                "Explore Koonafa Global’s GSA and travel trade services for Dubai, Abu Dhabi and Ras Al Khaimah.",
                f'<div class="wrap directory" id="markets">{intro}<nav aria-label="Browse by market">{cities}</nav>{"".join(sections)}</div>', hero=False)

def build():
    rows = load()
    for row in rows:
        path = ROOT / row["path"].strip("/") / "index.html"
        write(path, rak_page(row, rows) if row["city"] == "R" else existing_page(path.read_text(), row))
    write(ROOT / DIRECTORY.strip("/") / "index.html", directory(rows))
    for city, (name, market) in CITIES.items():
        target = ROOT / UAE.strip("/") / market / "index.html"
        block = f'<section class="section"><div class="wrap"><h2>GSA and travel trade services</h2><p>{link("Explore " + name + " representation and trade services", DIRECTORY + "#" + market)}</p></div></section>'
        write(target, update_block(target.read_text(), "UAE GSA DIRECTORY LINK", block, "</main>"))
    india_gsa = ROOT / "GSA.html"
    india_html = india_gsa.read_text()
    gsa_link = link("UAE GSA", DIRECTORY)
    if gsa_link not in india_html:
        anchor = '<a href="#faq">FAQs</a>'
        assert india_html.count(anchor) == 1
        write(india_gsa, india_html.replace(anchor, anchor + gsa_link))
    uae_hub = ROOT / "global/UAE/index.html"
    uae_html = uae_hub.read_text()
    if gsa_link not in uae_html:
        anchor = '<a href="/global/UAE/cruise/">Cruise</a>'
        assert anchor in uae_html
        write(uae_hub, uae_html.replace(anchor, anchor + gsa_link, 1))
    for filename in ("GSA.html", "global/UAE/index.html"):
        target = ROOT / filename
        block = f'<section class="section"><div class="wrap"><h2>UAE GSA and travel trade representation</h2><p>{link("Explore representation across Dubai, Abu Dhabi and Ras Al Khaimah", DIRECTORY)}</p></div></section>'
        write(target, update_block(target.read_text(), "UAE GSA DIRECTORY LINK", block, "</main>"))
    sitemap = ROOT / "sitemap.xml"
    new_routes = [DIRECTORY, *[r["path"] for r in rows if r["city"] == "R"]]
    xml = "\n".join(f"<url><loc>{BASE}{uri}</loc></url>" for uri in new_routes)
    write(sitemap, update_block(sitemap.read_text(), "RAS AL KHAIMAH GSA SERVICES", xml, "</urlset>"))

if __name__ == "__main__":
    build()
