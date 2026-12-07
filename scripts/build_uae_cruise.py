#!/usr/bin/env python3
"""Build the UAE cruise publication, sitemap and keyword/PPC maps."""
import csv
from dataclasses import dataclass
from html import escape
import json
import re
from urllib.parse import quote

from build_india import FOOTER, HOST, ROOT, SOCIAL_IMAGE
from build_india_dmc import link, page_list

BASE = "/global/UAE/cruise/"
UAE = "/global/UAE/"
CONTACT = "/global#contact"
GROUPS = {
    "Representation and trade sales": {1, 2, 3, 4, 6, 17, 18, 19, 20, 21, 22, 23, 26, 27, 28, 34, 41, 42,
                                      43, 44, 45, 49, 50, 56, 57, 60, 62, 70, 71, 75, 76, 95, 99, 100},
    "Port and turnaround operations": {7, 8, 9, 10, 11, 12, 25, 30, 31, 32, 33, 35, 36, 37, 38, 46, 51, 52, 58,
                                       63, 65, 68, 69, 72, 73, 74, 93, 94, 98},
    "Excursions and passenger planning": {5, 13, 14, 15, 16, 24, 29, 39, 40, 47, 48, 53, 54, 55, 59, 61, 64, 66,
                                           67, *range(77, 93), 96, 97},
}
TRAVELER = {14, 15, 16, 29, 30, 31, 32, 39, 40, 47, 48, 53, 54, 55, 59, 61, 64, 67, 73, *range(78, 93)}
EXISTING = {
    3: "/global/UAE/abu-dhabi/cruise-line-representation/",
    6: "/global/UAE/abu-dhabi/cruise-line-representation/",
    23: "/global/representation/cruise-yacht-and-maritime/river-cruise-b2b-representation-india-uae/",
    51: "/reports-and-resources/mice-trade-marketing/dubai-cruise-tourism-statistics-det/",
}
ALIASES = {4: 1, 5: 2, 18: 17, 35: 10}
SOURCES = {
    30: ("https://www.dubai.ae/visit/arriving-to-dubai/entering-dubai-by-sea", "Dubai Government guidance for arriving by sea"),
    31: ("https://www.dubai.ae/visit/arriving-to-dubai/entering-dubai-by-sea", "Dubai Government guidance for arriving by sea"),
    32: ("https://visitabudhabi.ae/en/sitecore/content/vad/home/plan-your-trip/cruises/cruise-schedule", "Experience Abu Dhabi cruise information"),
    53: ("https://visitabudhabi.ae/en/sitecore/content/vad/home/plan-your-trip/cruises/cruise-schedule", "Experience Abu Dhabi cruise schedule"),
    64: ("https://u.ae/en/information-and-services/visa-and-emirates-id/residence-visas/tourist-visa", "UAE Government visa information"),
}
CAMPAIGNS = (
    ("Cruise GSA & representation", "UAE and selected international cruise HQ markets, segmented", "18–55", {1, 2, 3, 19, 21, 22, 100}),
    ("Port agency & turnaround", "UAE and selected maritime buyer markets, segmented", "14–42", {7, 8, 9, 10, 11, 12, 25}),
    ("Shore excursions, B2B", "UAE and selected international cruise buyer markets", "8–26", {13, 66}),
    ("Shore excursions & hotel stays, traveler", "UAE and confirmed departure source markets", "8–26", {14, 15, 16, 47, 48}),
    ("Travel trade & portal procurement", "UAE and selected GCC or India trade markets", "10–30", {20, 41, 43, 44, 50}),
)


@dataclass(frozen=True)
class Page:
    number: int
    keyword: str
    title: str
    tagline: str
    guidance: str
    check: str
    volume: str
    intent: str
    group: str

    @property
    def path(self):
        if self.number == 1:
            return BASE
        slug = re.sub(r"[^a-z0-9]+", "-", self.keyword.casefold()).strip("-")
        return f"{BASE}{slug}/"

    @property
    def format(self):
        if self.number == 1:
            return "Pillar & Directory"
        if self.number in {59, 72, 73}:
            return "Comparison"
        if self.number in {18, 56, 61, 67, 95, 99}:
            return "Checklist"
        if self.number in {2, 19, 21, 22, 100}:
            return "Representation Page"
        return "Guide"


def load():
    with (ROOT / "config/uae-cruise-keyword-reference.csv").open() as handle:
        refs = {int(r["id"]): r for r in csv.DictReader(handle)}
    groups = {i: group for group, ids in GROUPS.items() for i in ids}
    assert sum(map(len, GROUPS.values())) == len(groups) == len(refs) == 100
    pages = []
    for line in (ROOT / "config/uae-cruise-editorial.txt").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        raw, override, title, tagline, guidance, check = map(str.strip, line.split("|"))
        number = int(raw)
        ref = refs[number]
        intent = ref["intent"].replace("-Info", "")
        if number in {4, 7, 8, 9, 20, 37, 56, 57, 62}:
            intent = "Commercial"
        if number in {51, 52, 63, 64, 68, 69, 71, 75}:
            intent = "Informational"
        pages.append(Page(number, override or ref["keyword"], title, tagline, guidance, check,
                          "" if override else ref["brief_volume"], intent, groups[number]))
    for field in ("number", "path", "keyword", "title", "tagline", "guidance", "check"):
        assert len({getattr(page, field) for page in pages}) == len(pages) == 100, field
    for page in pages:
        assert len(page.title) < 60 and len(page.tagline.split()) < 12, page
    targeting = {p.keyword for p in pages}
    assert all(refs[n]["keyword"] not in targeting for n in {*ALIASES, *EXISTING})
    return sorted(pages, key=lambda p: (p.intent == "Informational", -int(p.volume or "-1"))), refs


def render(page, pages):
    url = HOST + page.path
    title = escape(page.title)
    tagline = escape(page.tagline)
    description = f"{page.tagline} {page.guidance.split('. ', 1)[0].rstrip('.')}."
    if len(description) > 155:
        description = description[:151].rsplit(" ", 1)[0] + "…"
    desc = escape(description)
    trail = [("/global", "Global Services"), (UAE, "UAE"), (BASE, "UAE Cruise")]
    if page.number != 1:
        trail.append((page.path, page.title))
    crumb = " <span aria-hidden=\"true\">/</span> ".join(link(*item) for item in trail[:-1])
    schema = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": i, "name": label, "item": HOST + path}
                for i, (path, label) in enumerate(trail, 1)]},
            {"@type": "CollectionPage" if page.number == 1 else "WebPage", "@id": url,
             "name": page.title, "url": url, "description": description, "inLanguage": "en-AE",
             "publisher": {"@type": "Organization", "name": "Koonafa Global", "url": HOST + "/global"}},
        ]
    }, ensure_ascii=False).replace("<", "\\u003c")
    tabs = ""
    directory = ""
    if page.number == 1:
        directory = '<div class="wrap"><p><a href="/global/UAE/cruise/dubai-cruise-tourism/">Dubai Cruise Tourism · Travel Trade Guide ↗</a></p></div>\n'
        for group, anchor, label in zip(GROUPS, ("sales", "operations", "excursions"),
                                        ("Trade sales", "Port operations", "Shore excursions"), strict=True):
            tabs += f' <a class="btn btn-light" href="#{anchor}">{label}</a>'
            entries = page_list(p for p in pages if p.number != 1 and p.group == group)
            directory += f'<section id="{anchor}" class="section cream"><div class="wrap directory"><h2>{group}</h2>{entries}</div></section>'
    sources = f"<p>{link(*SOURCES[page.number])}</p>" if page.number in SOURCES else ""
    owner = f"<p>{link(EXISTING[page.number], 'Explore the related Koonafa page')}</p>" if page.number in EXISTING else ""
    related = sorted((candidate for candidate in pages if candidate.group == page.group and candidate != page),
                     key=lambda candidate: abs(page.number - candidate.number))[:3]
    text = quote(f"Hello Koonafa, I’d like to discuss {page.keyword}. ")
    cta = "Discuss cruise planning" if page.number in TRAVELER else "Discuss a cruise trade brief"
    brief = ("Share your sailing date, terminal and planned transfer or shore visit." if page.number in TRAVELER
             else "Share your fleet or product, ports, sailing window and the commercial or operating scope you need.")
    return f"""<!doctype html>
<!-- Generated by scripts/build_uae_cruise.py. -->
<html lang="en-AE">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Koonafa Global">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{HOST + SOCIAL_IMAGE}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg">
<link rel="stylesheet" href="/india/fonts.css">
<link rel="stylesheet" href="/reports-and-resources/reports.css">
<link rel="stylesheet" href="/global/destination-marketing/destination.css">
<link rel="stylesheet" href="/global-footer.css">
<script type="application/ld+json">{schema}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="mast"><div class="wrap mast-inner">
<a class="brand" href="/">Koonafa<small>Global</small></a>
<nav class="destination-nav" aria-label="Main navigation">{link('/global', 'Global Services')}{link(UAE, 'UAE')}{link(BASE, 'UAE Cruise')}{link(CONTACT, 'Contact')}</nav>
</div></header>
<main id="main">
<section class="hero hero-page"><div class="wrap">
<nav class="crumb" aria-label="Breadcrumb">{crumb} <span aria-hidden="true">/</span> <span aria-current="page">{title}</span></nav>
<h1>{title}</h1>
<p class="hero-lead">{tagline}</p>
<a class="btn btn-light" href="https://wa.me/919172712982?text={text}">{cta} on WhatsApp</a>{tabs}
</div></section>
<section class="section"><div class="wrap destination-copy">
<h2>{"Compare the options" if page.format == "Comparison" else "How to plan your next step"}</h2>
<p>{escape(page.guidance)}</p>
<h2>What to verify</h2><p>{escape(page.check)}</p>
{sources}{owner}
</div></section>
{directory}
<aside class="section cream"><div class="wrap destination-copy">
<h2>Discuss your plans</h2><p>{brief}</p>
<p>{link(CONTACT, 'See Koonafa contact options')}</p>
<h3>Related cruise topics</h3>
{page_list(related)}
{link(BASE, 'Browse UAE cruise topics')}
</div></aside>
</main>
{FOOTER}
</body>
</html>
"""


def write_maps(pages, refs):
    docs = ROOT / "docs"
    by_id = {page.number: page for page in pages}
    header = [
        "# UAE cruise SEO and keyword ownership map", "",
        "Monthly volumes are estimates copied from the supplied cruise brief. The brief does not include "
        "a raw Google Ads Keyword Planner export, geographic settings, network, language or reporting period. "
        "Reassigned topics carry no estimate from the original keyword. Within each intent priority, "
        "rows with a reported volume are ordered from highest to lowest.", "",
        "| Page # | Primary Target Keyword | Monthly Search Volume | Search Intent | SEO Title Tag (<60 chars) | Conversion Tagline (Hero Subtitle) | Page Format |",
        "| ---: | --- | ---: | --- | --- | --- | --- |",
    ]
    for i, p in enumerate(pages, 1):
        volume = f"{int(p.volume):,} (est.)" if p.volume else "Unverified"
        header.append(f"| {i} | {p.keyword} | {volume} | {p.intent} | {p.title} | {p.tagline} | [{p.format}]({HOST + p.path}) |")
    header.extend(["", "## Consolidated and existing search owners", "",
                   "| Query from the supplied brief | Designated landing page |", "| --- | --- |"])
    for n, parent in ALIASES.items():
        owner = by_id[parent]
        header.append(f"| {refs[n]['keyword']} | [{owner.title}]({HOST + owner.path}) |")
    for n, owner in EXISTING.items():
        header.append(f"| {refs[n]['keyword']} | [Existing owner]({HOST + owner}) |")
    header.extend(["", "Cruise-line brand queries were replaced with operator procurement and booking topics. "
                   "They are excluded from the proposed paid plan. The existing titles and URLs in the map "
                   "retain their established topics. Review Search Console query-to-page data after publishing.", "",
                   "## Google Ads planning", "",
                   "The PPC CSV maps candidates to exact and phrase match, audience, geography and landing page. "
                   "Its AED bands are the brief's illustrative campaign estimates, not keyword-level Planner "
                   "bids. Keep all candidates on hold pending scope checks and fresh Planner exports. "
                   "Start approved campaigns on exact match and test phrase match after reviewing search terms. "
                   "Use qualified enquiries as the primary conversion and WhatsApp clicks as a secondary event. "
                   "Keep consumer shore excursions separate from port agency and representation campaigns.", ""])
    (docs / "UAE_CRUISE_100_SEO_PAGES.md").write_text("\n".join(header))
    with (docs / "UAE_CRUISE_PPC_MAP.csv").open("w", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["Page", "Campaign", "Ad group", "Primary keyword", "Exact", "Phrase", "Intent",
                    "Brief monthly estimate", "Verified Planner volume", "Verified competition", "Verified bid low AED",
                    "Verified bid high AED", "Unverified brief campaign bid band AED", "Candidate geographies",
                    "Status", "Landing page", "Suggested negative keywords", "Primary conversion"])
        for i, p in enumerate(pages, 1):
            plan = next(((name, geo, band) for name, geo, band, ids in CAMPAIGNS if p.number in ids), None)
            campaign, geo, band = plan or ("", "", "")
            negatives = "jobs; careers; vacancy; salary; free pdf; dhow dinner cruise; marina dinner cruise"
            if p.number not in TRAVELER:
                negatives += "; cheap cruise tickets; cabins for sale"
            conversion = "Qualified traveler enquiry" if p.number in TRAVELER else "Qualified trade brief"
            w.writerow([i, campaign, p.title if plan else "", p.keyword, f"[{p.keyword}]" if plan else "",
                        f'"{p.keyword}"' if plan else "", p.intent, p.volume, "", "", "", "", band, geo,
                        "Hold pending service and Planner verification" if plan else "Organic only",
                        HOST + p.path, negatives if plan else "", conversion if plan else ""])


def main():
    pages, refs = load()
    for page in pages:
        file = ROOT / page.path.lstrip("/") / "index.html"
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(render(page, pages))
    sitemap = "sitemap-uae-cruise.xml"
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    lines.extend(f"  <url><loc>{HOST + p.path}</loc></url>" for p in pages)
    lines.append(f"  <url><loc>{HOST}/global/UAE/cruise/dubai-cruise-tourism/</loc></url>")
    (ROOT / sitemap).write_text("\n".join([*lines, "</urlset>", ""]))
    index = ROOT / "sitemap-index.xml"
    current = index.read_text()
    if f"/{sitemap}</loc>" not in current:
        index.write_text(current.replace("</sitemapindex>",
                         f"  <sitemap><loc>{HOST}/{sitemap}</loc></sitemap>\n</sitemapindex>"))
    write_maps(pages, refs)
    print(f"Generated {len(pages)} UAE cruise pages.")


if __name__ == "__main__":
    main()
