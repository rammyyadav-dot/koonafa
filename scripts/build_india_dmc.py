#!/usr/bin/env python3
"""Generate Koonafa’s India DMC pages and the SEO and PPC ownership maps."""
import csv
from dataclasses import dataclass
from html import escape
import json
import re
from urllib.parse import quote

from build_india import FOOTER, HOST, ROOT, SOCIAL_IMAGE

BASE = "/india/dmc/"
CONTACT = "/global#contact"
GROUPS = (
    ("India DMC and inbound operations", "Trade", {1, 2, 3, 4, 7, 9, 14, 15, 24, 25, 26, 27, 29, 30, 31, 32, 41, 42, 59, 60, 61, 68, 69, 70, 98, 99, 100}),
    ("Cities and cross-border programmes", "Trade", {16, 17, 18, 19, 20, 21, 22, *range(33, 41)}),
    ("Specialist tourism and events", "Trade", {10, 11, 12, 43, 44, 45, 46, 47, 48, 49, 75, 95, 96, 97}),
    ("International source markets", "Trade", set(range(51, 59))),
    ("Partner systems and marketing", "Trade", {8, 62, 63, 64, 67, 71, 72, 73, 74, *range(77, 83), 90, 91, 92, 93}),
    ("Traveler and agency planning", "Traveler", {5, 6, 13, 23, 28, 50, 65, 66, 76, *range(83, 90), 94}),
)
ALIASES = {2: 1, 9: 3, 28: 5, 29: 61, 41: 3, 42: 4, 59: 1, 60: 76, 24: 87}
EXISTING = {
    31: "/GSA",
    38: "/global/representation/religious-and-spiritual-tourism/religious-tourism-dmc-india/",
    43: "/global/representation/religious-and-spiritual-tourism/religious-tourism-dmc-india/",
    63: "/india/tourism-and-trade-support/travel-operations/tourism-ministry-recognition-consultancy-india/",
    71: "/gsa/destination-marketing-agency-india.html",
    72: "/gsa/destination-fam-trips-india.html",
    79: "/india/tourism-and-trade-support/travel-operations/travel-agency-registration-and-licensing-india/",
    80: "/india/tourism-and-trade-support/travel-operations/travel-agency-registration-and-licensing-india/",
}
SOURCES = {
    13: ("https://www.prod.incredibleindia.gov.in/content/incredible-india-v2/en/itineraries/pan-india/traversing-the-golden-triangle.html", "Incredible India Golden Triangle itinerary"),
    62: ("https://www.iata.org/en/services/travel-agency-program/travel-agent-resources/", "IATA travel agency accreditation"),
    64: ("https://iato.in/", "Indian Association of Tour Operators"),
    87: ("https://indianvisaonline.gov.in/evisa/", "Indian Visa Online official e-Visa portal"),
}
PPC = {
    "Inbound B2B DMC": ("UK, USA, UAE, Singapore (separate market targets)", {1, 3, 4, 7, 51, 52, 54, 55}),
    "Specialist DMC and groups": ("India and selected inbound source markets, split by market", {10, 11, 12, 25, 46, 47}),
    "Retail and corporate travel": ("India, separated by leisure and corporate audience", {6, 13, 14, 23}),
    "Trade platforms and partnerships": ("India and UAE, separated by market", {8, 30, 73, 74, 100}),
}


@dataclass(frozen=True)
class Page:
    number: int
    keyword: str
    title: str
    subtitle: str
    approach: str
    check: str
    intent: str
    volume: str
    format: str
    group: str
    audience: str

    @property
    def path(self):
        if self.number == 1:
            return BASE
        slug = re.sub(r"[^a-z0-9]+", "-", self.keyword.lower()).strip("-")
        return f"{BASE}{slug}/"


def load():
    with (ROOT / "config/india-dmc-keyword-reference.csv").open() as handle:
        reference = {int(row["reference_id"]): row for row in csv.DictReader(handle)}
    owners = {number: (group, audience) for group, audience, numbers in GROUPS for number in numbers}
    assert sum(len(numbers) for _, _, numbers in GROUPS) == len(owners) == len(reference) == 100
    pages = []
    for line in (ROOT / "config/india-dmc-editorial.txt").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        index, override, title, subtitle, approach, check = line.split("|")
        number = int(index)
        ref = reference[number]
        group, audience = owners[number]
        fmt = "Pillar & Directory" if number == 1 else "Service Guide" if ref["intent"] == "Transactional" else "Guide"
        if "template" in title.lower():
            fmt = "Template"
        elif number in (26, 28, 65, 66, 94):
            fmt = "Comparison"
        intent = "Commercial" if number in (5, 8, 26, 29, 41, 63, 72, 74) else ref["intent"]
        if number in (42, 67, 76, 77, 78, 79, 80, 81, 82):
            intent = "Informational"
        pages.append(Page(number, override or ref["keyword"], title, subtitle, approach, check, intent,
                          "" if override else ref["reported_volume"], fmt, group, audience))
    for field in ("number", "path", "keyword", "title", "subtitle", "approach", "check"):
        assert len({getattr(page, field) for page in pages}) == len(pages) == 100, field
    for page in pages:
        assert len(page.title) < 60 and len(page.subtitle.split()) < 12, page
    assert all(reference[number]["keyword"] not in {p.keyword for p in pages}
               for number in {*ALIASES, *EXISTING, 5, 81, 82})
    return sorted(pages, key=lambda p: (p.intent == "Informational", -int((p.volume or "-1").replace(",", "")))), reference


def link(path, label):
    return f'<a href="{escape(path)}">{escape(label)}</a>'


def page_list(pages, class_name=""):
    return f'<ul class="{class_name}">' + "".join(f"<li>{link(p.path, p.title)}</li>" for p in pages) + "</ul>"


def render(page, pages, *, base=BASE, label="India DMC", groups=GROUPS,
           sources_by_id=SOURCES, existing=EXISTING, directory_labels=None, extra="",
           generator="build_india_dmc.py"):
    title, subtitle = escape(page.title), escape(page.subtitle)
    description = escape(f"{page.subtitle} {page.approach.split('. ', 1)[0].rstrip('.')}.")
    if len(description) > 155:
        description = description[:151].rsplit(" ", 1)[0] + "…"
    url = HOST + page.path
    trail = [("/global", "Global Services"), ("/india", "India"), (base, label)]
    if page.number != 1:
        trail.append((page.path, page.title))
    crumbs = " <span aria-hidden=\"true\">/</span> ".join(link(path, label) for path, label in trail[:-1])
    related = sorted((other for other in pages if page.group == other.group and page != other),
                     key=lambda other: abs(page.number - other.number))[:3]
    sources = f'<p class="dmc-source">{link(*sources_by_id[page.number])}</p>' if page.number in sources_by_id else ""
    established = f'<p>{link(existing[page.number], "Explore the related Koonafa service")}</p>' if page.number in existing else ""
    directory = ""
    buttons = ""
    if page.number == 1:
        labels = directory_labels or {"Trade": "For travel agents and tour operators", "Traveler": "For travelers and travel buyers"}
        for audience, heading in labels.items():
            directory += f'<section id="{audience.lower()}" class="section cream"><div class="wrap directory"><h2>{heading}</h2>'
            for group, track, _ in groups:
                if track == audience:
                    directory += f"<h3>{escape(group)}</h3>" + page_list(p for p in pages if p.group == group and p != page)
            directory += "</div></section>"
        buttons = ("<a class='btn btn-light' href='#trade'>For travel trade</a> <a class='btn btn-light' href='#traveler'>For travelers</a>"
                   if directory_labels is None else " ".join(f"<a class='btn btn-light' href='#{key.lower()}'>{heading}</a>"
                                                           for key, heading in labels.items()))
    if page.number == 100:
        briefing = "Share your source market, itinerary, dates, passenger counts and required services."
    elif page.audience == "Traveler":
        briefing = "Share your destinations, travel dates and the support you need."
    else:
        briefing = "Share your source market, target route, dates and buyer requirements."
    if directory_labels is not None:
        briefing = "Share your company, product, buyer market, launch window and required decision."
    subject = quote(f"Hello Koonafa, I would like to discuss {page.keyword}. ")
    whatsapp = f"https://wa.me/919172712982?text={subject}"
    cta_label = "Discuss a trade brief" if page.audience == "Trade" or directory_labels is not None else "Ask about trip planning"
    graph = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": index, "name": label, "item": HOST + path}
                for index, (path, label) in enumerate(trail, 1)]},
            {"@type": "CollectionPage" if directory else "WebPage", "@id": url, "url": url,
             "inLanguage": "en-IN", "name": page.title,
             "publisher": {"@type": "Organization", "name": "Koonafa Global", "url": HOST + "/global"}},
        ],
    }
    schema = json.dumps(graph, ensure_ascii=False).replace("<", "\\u003c")
    document = f"""<!doctype html>
<!-- Generated by scripts/{generator}. -->
<html lang="en-IN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{description}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Koonafa Global">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{description}">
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
<nav class="destination-nav" aria-label="Main navigation">{link('/global', 'Global Services')}{link('/india', 'India')}{link(base, label)}{link(CONTACT, 'Contact')}</nav>
</div></header>
<main id="main">
<section class="hero hero-page"><div class="wrap">
<nav class="crumb" aria-label="Breadcrumb">{crumbs} <span aria-hidden="true">/</span> <span aria-current="page">{label if directory else title}</span></nav>
<h1>{title}</h1>
<p class="hero-lead">{subtitle}</p>
<a class="btn btn-light" href="{escape(whatsapp)}">{cta_label} on WhatsApp</a>
{buttons}
</div></section>
<section class="section"><div class="wrap destination-copy">
<h2>{"Planning your India programme" if page.format != "Comparison" else "Compare your options"}</h2>
<p>{escape(page.approach)}</p>
<h2>{"What to verify before you commit" if page.intent != "Informational" else "Put it into practice"}</h2>
<p>{escape(page.check)}</p>
{sources}{established}{extra}
</div></section>
{directory}
<aside class="section cream"><div class="wrap destination-copy">
<h2>Plan your next step</h2><p>{escape(briefing)}</p>
<p>{link(CONTACT, 'See Koonafa contact options')}</p>
<h3>Related India travel topics</h3>{page_list(related)}
{link(base, f'Browse all {label} topics')}
</div></aside>
</main>
{FOOTER}
</body>
</html>
"""

    from build_dmc_destinations import enrich_existing
    return enrich_existing(document, page.path)


def write_maps(pages, reference):
    docs = ROOT / "docs"
    numbered = {page.number: (index, page) for index, page in enumerate(pages, 1)}
    lines = [
        "# India DMC and travel trade SEO plan", "",
        "Monthly search figures are estimates transcribed from the supplied India DMC planning brief. "
        "The brief contains no raw Keyword Planner export, reporting window, language or network settings. "
        "New topics have no reported volume. Commercial and transactional topics appear first, ordered by "
        "the brief's reported volume within the priority band.", "",
        "| Page # | Primary Target Keyword | Monthly Search Volume | Search Intent | SEO Title Tag (<60 chars) | Conversion Tagline (Hero Subtitle) | Page Format |",
        "| ---: | --- | ---: | --- | --- | --- | --- |",
    ]
    for index, page in enumerate(pages, 1):
        metric = f"{page.volume} (est.)" if page.volume else "Unverified"
        lines.append(f"| {index} | {page.keyword} | {metric} | {page.intent} | {page.title} | {page.subtitle} | [{page.format}]({HOST + page.path}) |")
    lines.extend(["", "## Consolidated and existing owners", "",
                  "| Query from the brief | Assigned URL |", "| --- | --- |"])
    for number, owner in sorted(ALIASES.items()):
        page = numbered[owner][1]
        lines.append(f"| {reference[number]['keyword']} | [{page.title}]({HOST + page.path}) |")
    for number, path in sorted(EXISTING.items()):
        lines.append(f"| {reference[number]['keyword']} | [Existing page]({HOST + path}) |")
    lines.extend(["", "The broad best-agency query is addressed by the agency shortlist guide. "
                  "The tax-specific GST and TCS keywords were excluded from the new cluster, with "
                  "practical invoice and payment workflows added as separate topics.", "",
                  "## Google Ads planning", "",
                  "The PPC CSV maps proposed exact and phrase variants to their landing pages. "
                  "All candidates are held for a fresh Keyword Planner export and confirmation that the "
                  "advertised service can be delivered. Keep source markets and B2B/B2C acquisition in "
                  "separate campaigns. Use qualified trade briefs as the primary conversion for B2B. "
                  "Measure WhatsApp clicks as secondary events. Add phrase only after reviewing search terms. "
                  "The brief's campaign CPC bands are unverified and should not be used as live bids.", ""])
    (docs / "INDIA_DMC_100_SEO_PAGES.md").write_text("\n".join(lines))
    with (docs / "INDIA_DMC_PPC_MAP.csv").open("w", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["Page", "Campaign", "Ad group", "Primary keyword", "Exact", "Phrase",
                         "Search intent", "Brief monthly search estimate", "Verified Planner volume",
                         "Verified competition", "Verified top of page bid low INR",
                         "Verified top of page bid high INR", "Suggested geographies", "Status",
                         "Landing page", "Suggested negatives", "Primary conversion"])
        for index, page in enumerate(pages, 1):
            selection = next(((name, geo) for name, (geo, numbers) in PPC.items() if page.number in numbers), None)
            campaign, geo = selection or ("", "")
            negatives = "jobs; salary; internship; free pdf; how to start; registration; license"
            if selection and page.audience == "Trade":
                negatives += "; cheap packages; train status; visa status"
            writer.writerow([index, campaign, page.title if selection else "", page.keyword,
                             f"[{page.keyword}]" if selection else "", f'"{page.keyword}"' if selection else "",
                             page.intent, page.volume.replace(",", ""), "", "", "", "", geo,
                             "Hold pending service and Planner verification" if selection else "Organic only",
                             HOST + page.path, negatives if selection else "",
                             "Qualified trade brief" if selection and page.audience == "Trade" else
                             "Qualified trip enquiry" if selection else ""])


def main():
    pages, reference = load()
    for page in pages:
        target = ROOT / page.path.lstrip("/") / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(page, pages))
    sitemap_name = "sitemap-india-dmc.xml"
    sitemap = ['<?xml version="1.0" encoding="UTF-8"?>',
               '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sitemap.extend(f"  <url><loc>{HOST + page.path}</loc></url>" for page in pages)
    (ROOT / sitemap_name).write_text("\n".join([*sitemap, "</urlset>", ""]))
    index = ROOT / "sitemap-index.xml"
    contents = index.read_text()
    if f"/{sitemap_name}</loc>" not in contents:
        index.write_text(contents.replace("</sitemapindex>",
                          f"  <sitemap><loc>{HOST}/{sitemap_name}</loc></sitemap>\n</sitemapindex>"))
    write_maps(pages, reference)
    print(f"Generated {len(pages)} India DMC pages.")


if __name__ == "__main__":
    main()
