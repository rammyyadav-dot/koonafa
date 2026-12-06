"""Publish the approved event, DMC and representation buyer architecture."""
import csv
import json
import re
from collections import defaultdict
from html import escape
from urllib.parse import quote
from xml.etree import ElementTree as ET

from build_uae_gsa import BASE, FOOTER, ROOT, link, update_block, write
from dubai_mice_editorial import HUB_TITLE, WHY_DUBAI, add_editorial
from dubai_event_company_guide import ROUTE as EVENT_COMPANIES, add_guide

GLOBAL = ("/global", "Global", "/global/mice-dmc/")
DUBAI = ("/global/UAE/dubai/services/mice-events/", "Dubai MICE & Events",
         "/global/UAE/dubai/services/mice-events/buyer-guides/")
INDIA = ("/india/dmc/", "India DMC", "/india/dmc/buyer-guides/")
GSA = ("/gsa/", "GSA & Representation", "/gsa/representation/")
REPORTS = ("/reports-and-resources/", "Reports & Resources", "/reports-and-resources/mice-buyer-guides/")
HUB_NAMES = {
    GLOBAL: "Corporate Events, Congresses & DMCs",
    DUBAI: "Dubai & Gulf Event Planning",
    INDIA: "India DMC & Travel Trade",
    GSA: "Hospitality & Tourism Representation",
    REPORTS: "MICE Templates & Buyer Guides",
}
SOURCES = {
    "dubai": ("Dubai Business Events venue finder", "https://www.visitdubai.com/en/mice/plan-a-business-event/explore-dubai-venues"),
    "planning": ("Dubai Business Events planning resources", "https://www.visitdubai.com/en/mice/plan-a-business-event"),
    "india": ("India Convention Promotion Bureau venue directory", "https://icpb.in/destinations"),
    "calendar": ("Dubai Business Events calendar", "https://www.visitdubai.com/en/mice/events-calendar"),
}
REFERENCES = {
    **{n: ("dubai",) for n in (2, 3, 7, 26, 27, 28, 31, 32, 37, 44)},
    **{n: ("india",) for n in (22, 23, 24, 25, 54, 56, 57, 58, 95)},
    6: ("planning",), 93: ("planning", "calendar"), 97: ("planning",),
}
OVERRIDES = {
    1: ("corporate events DMC", "Corporate Events DMC for Global Groups"),
    3: ("corporate event venues in Dubai", "Corporate Event Venues in Dubai"),
    4: ("combined meeting and gala packages", "Combined Meeting and Gala Packages"),
    6: ("meetings and events in Dubai", "Meetings & Events in Dubai | MICE Planning"),
    8: ("congress organisers and DMCs", "Congress Organisers & DMCs for Events"),
    9: ("B2B travel agents in India", "B2B Travel Agents in India | Trade Network"),
    20: ("hotel GSA representation India and UAE", "Hotel GSA Representation in India & UAE"),
    35: ("Dubai destination wedding planners", "Dubai Destination Wedding Planners for B2B"),
    47: ("VIP airport meet and greet Dubai groups", "VIP Airport Meet & Greet for Dubai Groups"),
    52: ("B2B DMC for Golden Triangle India", "Golden Triangle India DMC for B2B Tours"),
    57: ("Hyderabad conference and PCO services", "Hyderabad Conference & PCO Services"),
    78: ("hospitality digital marketing agency Dubai", "Hospitality Digital Marketing Agency Dubai"),
    81: ("FAM trip management for tourism boards", "FAM Trip Management for Tourism Boards"),
    89: ("B2B travel trade CRM outreach", "B2B Travel Trade CRM & Account Outreach"),
    90: ("India market entry strategy for global DMCs", "India Market Entry Strategy for Global DMCs"),
    93: ("Dubai MICE market intelligence report", "Dubai MICE Market Intelligence Report"),
    94: ("MICE group hotel attrition calculation", "MICE Group Hotel Attrition Calculation Guide"),
    95: ("corporate incentive travel trends India", "Corporate Incentive Travel Trends in India"),
    96: ("MICE RFP template", "MICE RFP Template for Corporate Events"),
}
RELATED = (
    (1, 4, 8, 91, 96), (2, 3, 6, 7, 26, 31, 37, 97), (5, 33, 34, 35, 53, 98),
    (27, 29, 30, 32, 48), (28, 42, 44, 93), (36, 47, 94), (21, 43, 49, 50),
    (38, 39, 40, 41, 45, 46), (9, 10, 12, 14, 89), (11, 13, 51, 52, 55, 92),
    (22, 23, 24, 25, 54, 56, 57, 58, 95), (59, 60, 61, 62, 65, 72),
    (63, 64, 67, 68, 69, 70, 73, 74, 75), (15, 17, 19, 71, 80, 81, 90),
    (16, 77, 78, 79, 86, 87, 88, 100), (18, 20, 66, 76, 82, 83, 84, 85, 99),
)
SITEMAP = "sitemap-mice-buyer.xml"
STYLE = GLOBAL[2] + "buyer.css"


def hub(number):
    if number >= 91:
        return REPORTS
    if number >= 76 or number in {15, 17, 18, 19, 20, 66, 71}:
        return GSA
    if 26 <= number <= 50 or number in {2, 3, 5, 6, 7, 21}:
        return DUBAI
    if number >= 51 or number in {9, 10, 11, 12, 13, 14, 16, 22, 23, 24, 25}:
        return INDIA
    return GLOBAL


def file_for(path):
    return ROOT / (path.strip("/") + ("/index.html" if path.endswith("/") else ".html"))


def load_rows():
    editorial = {}
    for line in (ROOT / "config/mice-buyer-editorial.txt").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        number, route, tagline, overview, check, brief = line.split("|")
        number = int(number)
        editorial[number] = (route, tagline, overview, check, brief)
    with (ROOT / "config/mice-buyer-keywords.tsv").open(newline="", encoding="utf-8") as source:
        rows = list(csv.DictReader(source, delimiter="\t"))
    for row in rows:
        number = int(row["source_row"])
        route, tagline, overview, check, brief = editorial[number]
        source_keyword = row["keyword"]
        keyword, title = OVERRIDES.get(number, (source_keyword, row["title"]))
        section = hub(number)
        row.update(number=number, source_keyword=source_keyword, keyword=keyword, heading=title, title=title + " | Koonafa",
                   tagline=tagline, overview=overview, check=check, brief=brief, hub=section,
                   path=route if route.startswith("/") else section[2] + route + "/",
                   existing=route.startswith("/"))
        if len(row["title"]) >= 60:
            row["title"] = title
    assert len(rows) == len(editorial) == len({r["path"] for r in rows}) == 100
    assert len({r["keyword"].casefold() for r in rows}) == len({r["title"].casefold() for r in rows}) == 100
    assert all(len(r["title"]) < 60 and len(r["tagline"].split()) < 12 for r in rows)
    priority = {"Transactional": 0, "Commercial": 1, "Informational": 2}
    return sorted(rows, key=lambda row: (priority[row["intent"]], row["number"]))


def list_links(items):
    return "<ul>" + "".join(f"<li>{link(label, url)}</li>" for label, url in items) + "</ul>"


def enquiry(row):
    message = f"Hello Koonafa Global, I would like to discuss {row['heading']}.\n\nCompany:\nDates:\nGroup or market:\nScope:"
    return "https://wa.me/919172712982?text=" + quote(message)


def body(row, peers):
    number = row["number"]
    related = [(peer["heading"], peer["path"]) for peer in peers if peer != row]
    related.append((HUB_NAMES[row["hub"]], row["hub"][2]))
    sources = [SOURCES[key] for key in REFERENCES.get(number, ())]
    source_links = "<h3>Planning references</h3>" + list_links(sources) if sources else ""
    action = "" if row["intent"] == "Informational" else (
        f'<p class="kb-actions">{link("Discuss your brief on WhatsApp", enquiry(row))} '
        f'{link("Email Koonafa", "mailto:Hello@koonafa.com?subject=" + quote(row["heading"]))}</p>'
    )
    check_label = "What to verify" if number < 91 else "How to apply it"
    deliverable_label = "What to include in your brief" if number < 91 else "Put it to work"
    return f"""<section id="trade-planning" class="kb-section" aria-labelledby="kb-brief">
<h2 id="kb-brief">{escape(row["tagline"])}</h2>
<p>{escape(row["overview"])}</p>
<h3>{check_label}</h3><p>{escape(row["check"])}</p>
<h3>{deliverable_label}</h3><p>{escape(row["brief"])}</p>
{source_links}{action}
<nav class="kb-links" aria-label="Related trade pages"><h3>Related trade pages</h3>{list_links(related)}</nav>
</section>"""


def document(title, heading, tagline, description, path, section, content, *, directory=False, action=None):
    parent, label, index = section
    trail = [("Home", "/"), (label, parent)]
    if not directory:
        trail.append((HUB_NAMES[section], index))
    page_url = BASE + path
    graph = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage" if directory else "WebPage", "name": title,
         "url": page_url, "description": description},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": name, "item": BASE + url}
            for i, (name, url) in enumerate([*trail, (heading, path)], 1)]},
    ]}
    description = escape(description, quote=True)
    title = escape(title, quote=True)
    header_links = " ".join(link(top[1], top[0]) for top in HUB_NAMES)
    breadcrumbs = " / ".join(link(*item) for item in trail)
    hero_action = f'<p class="kb-actions">{link(*action)}</p>' if action else ""
    return f"""<!doctype html>
<!-- Generated by scripts/build_mice_buyer.py -->
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{description}">
<link rel="canonical" href="{page_url}"><meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="website"><meta property="og:site_name" content="Koonafa Global">
<meta property="og:title" content="{title}"><meta property="og:description" content="{description}">
<meta property="og:url" content="{page_url}"><meta property="og:image" content="{BASE}/og-image.jpg">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{description}"><meta name="twitter:image" content="{BASE}/og-image.jpg">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600&amp;family=Plus+Jakarta+Sans:wght@400;500;600;700&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="/global/hotel-distribution/distribution.css">
<link rel="stylesheet" href="{STYLE}"><link rel="stylesheet" href="/global-footer.css">
<script type="application/ld+json">{json.dumps(graph, ensure_ascii=False).replace("<", chr(92) + "u003c")}</script>
</head><body class="kb-page"><a class="skip" href="#main">Skip to content</a>
<header class="mast"><div class="wrap"><a class="wordmark" aria-label="Koonafa Global" href="/global">KOONAFA</a>
<nav aria-label="Primary">{header_links}</nav></div></header>
<main id="main"><section class="kb-hero"><div class="kb-section">
<nav class="kb-crumb" aria-label="Breadcrumb">{breadcrumbs}</nav>
<h1>{escape(heading)}</h1><p>{escape(tagline)}</p>{hero_action}</div></section>
{content}</main>{FOOTER}</body></html>
"""


def update_owner(row, content):
    path = file_for(row["path"])
    html = path.read_text(encoding="utf-8")
    assert f'href="{BASE}{row["path"]}"' in html, row["path"]
    html = update_block(html, "MICE BUYER STYLES", f'<link rel="stylesheet" href="{STYLE}">', "</head>")
    title = escape(row["title"], quote=True)
    html = re.sub(r"<title>.*?</title>", lambda _: f"<title>{title}</title>", html, count=1, flags=re.S)
    html = re.sub(r'(<meta\s+(?:name|property)="(?:og|twitter):title"\s+content=")[^"]*(")',
                  lambda match: match[1] + title + match[2], html)
    # Keep the owner's heading and place the brief subtitle inside its original hero.
    hero = re.search(r'<h1\b[^>]*>.*?</h1>', html, flags=re.S)
    if hero and "MICE BUYER HERO START" not in html:
        insertion = hero.end()
        html = html[:insertion] + "<!-- MICE BUYER HERO START --><!-- MICE BUYER HERO END -->" + html[insertion:]
    if "MICE BUYER HERO START" in html:
        html = update_block(html, "MICE BUYER HERO",
                            f'<p class="kb-hero-note">{escape(row["tagline"])}</p>', "</main>")
    write(path, update_block(html, "MICE BUYER DETAIL", content, "</main>"))


def build_pages(rows):
    indexed = {row["number"]: row for row in rows}
    by_hub = defaultdict(list)
    for row in rows:
        by_hub[row["hub"]].append(row)
        group = next(group for group in RELATED if row["number"] in group)
        content = body(row, [indexed[number] for number in group])
        if row["existing"]:
            if row["path"] == DUBAI[0]:
                row["title"] = HUB_TITLE
            update_owner(row, content)
            continue
        path = file_for(row["path"])
        if path.exists() and "Generated by scripts/build_mice_buyer.py" not in path.read_text():
            raise ValueError(f"Existing route requires an ownership decision: {row['path']}")
        description = row["overview"]
        if len(description) > 155:
            description = description[:151].rsplit(" ", 1)[0] + "…"
        action = (("Read the planning guide", "#trade-planning") if row["intent"] == "Informational"
                  else ("Discuss your brief on WhatsApp", enquiry(row)))
        write(path, document(row["title"], row["heading"], row["tagline"], description, row["path"],
                             row["hub"], content, action=action))

    for section, items in by_hub.items():
        parent, _, route = section
        heading = HUB_NAMES[section]
        directory = '<section class="kb-section kb-links" id="directory"><h2>Explore the guides</h2>'
        directory += list_links((row["heading"], row["path"]) for row in items) + "</section>"
        write(file_for(route), document(heading + " | Koonafa", heading, "Find the right guide for your brief",
                                        "Koonafa Global buyer guides for " + heading + ".", route,
                                        section, directory, directory=True, action=("Browse guides", "#directory")))
        nav = f'<nav class="kb-section kb-links" aria-label="{escape(heading)}"><h2>{link(heading, route)}</h2>'
        nav += list_links((r["heading"], r["path"]) for r in items[:4]) + "</nav>"
        path = file_for(parent)
        html = path.read_text(encoding="utf-8")
        html = update_block(html, "MICE BUYER STYLES", f'<link rel="stylesheet" href="{STYLE}">', "</head>")
        anchor = "</main>" if "</main>" in html else "<!-- SHARED GLOBAL FOOTER START -->"
        write(path, update_block(html, "MICE BUYER DIRECTORY", nav, anchor))


def build_sitemap(rows):
    namespace = "{http://www.sitemaps.org/schemas/sitemap/0.9}"
    known = {element.text for file in ROOT.glob("sitemap*.xml") if file.name != SITEMAP
             for element in ET.parse(file).getroot().iter(namespace + "loc")}
    redirects = {parts[0] for line in (ROOT / "_redirects").read_text().splitlines()
                 if len(parts := line.split()) == 3 and parts[2] == "301"}
    routes = [EVENT_COMPANIES, WHY_DUBAI, *[hub[2] for hub in HUB_NAMES], *[r["path"] for r in rows]]
    urls = "\n".join(f"  <url><loc>{BASE}{route}</loc></url>" for route in routes
                     if BASE + route not in known and route not in redirects)
    write(ROOT / SITEMAP, '<?xml version="1.0" encoding="UTF-8"?>\n'
          f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n')
    index = ROOT / "sitemap-index.xml"
    write(index, update_block(index.read_text(), "MICE BUYER SITEMAP",
                              f"  <sitemap><loc>{BASE}/{SITEMAP}</loc></sitemap>", "</sitemapindex>"))


def build_maps(rows):
    markdown = [
        "# Koonafa Global SEO page architecture", "",
        "Prioritised by transactional, commercial and informational intent. Page numbers below are priority order.",
        "The supplied matrix lists every volume as a live Keyword Planner pull. The table uses Pending GKP throughout.",
        "Canonical owners and the original attachment row IDs are in the PPC map.", "",
        "| Page # | Primary Target Keyword | Monthly Search Volume | Search Intent | SEO Title Tag (<60 chars) | Conversion Tagline (Hero Subtitle) | Page Format |",
        "|---:|---|---|---|---|---|---|",
    ]
    fields = ["Priority", "Source row", "Source keyword", "Campaign", "Ad group", "Keyword", "Match type", "Planner seed",
              "Search intent", "Average monthly searches", "Competition", "Top of page bid low",
              "Top of page bid high", "Metrics status", "Landing page", "Organic route",
              "Page format", "Recommended geo", "Paid status", "Starter negative themes"]
    with (ROOT / "docs/KOONAFA_MICE_PPC_MAP.csv").open("w", newline="", encoding="utf-8") as file, \
         (ROOT / "docs/KOONAFA_MICE_KEYWORD_PLANNER_SEEDS.csv").open("w", newline="", encoding="utf-8") as seeds:
        output = csv.writer(file, lineterminator="\n")
        output.writerow(fields)
        seed_writer = csv.writer(seeds, lineterminator="\n")
        seed_writer.writerow(["Keyword"])
        for priority, row in enumerate(rows, 1):
            kind = row["format"]
            title = row["title"].replace("|", "&#124;")
            markdown.append(f'| {priority} | {row["keyword"]} | Pending GKP | {row["intent"]} | '
                            f'{title} | {row["tagline"]} | {kind} |')
            research = row["number"] >= 91
            match = row["match"]
            keyword = row["keyword"]
            notation = f"[{keyword}]" if match == "Exact" else f'"{keyword}"'
            geo = {INDIA: "India outbound or target inbound source market",
                   DUBAI: "UAE and separate selected source markets",
                   GSA: "India buyer market or separate principal source market",
                   GLOBAL: "Separate qualified source markets",
                   REPORTS: "Source market of the relevant service"}[row["hub"]]
            negatives = "jobs; salary; internship; course; certification"
            if not research and row["number"] not in {5, 33, 34, 35, 53, 74, 75, 85, 88}:
                negatives += "; birthday party; consumer ticket"
            output.writerow([priority, row["number"], row["source_keyword"], HUB_NAMES[row["hub"]], row["ad_group"], notation,
                             match, keyword, row["intent"], "", "", "", "", "Pending GKP",
                             BASE + row["path"], "Existing canonical" if row["existing"] else "New canonical",
                             kind, geo, "Research only" if research else "Draft pending volume and scope review",
                             negatives])
            seed_writer.writerow([keyword])
    markdown += [
        "", "## Google Ads Keyword Planner", "",
        "Use the seeds in Get search volume and forecasts. Run each source market separately and record the geography, language, Search Network and date range. Join the exported keyword metrics to the Planner seed in the PPC map. Google pools close variants for historical volume, so preserve one organic owner and avoid summing overlapping variants.",
        "", "Ads remain a draft. Research and template topics are listed for measurement and organic discovery. Check search terms and landing-page fit before using the suggested negatives.",
        "", "[Google Ads Keyword Planner metrics](https://support.google.com/google-ads/answer/3022575/about-keyword-planner-forecasts)",
    ]
    write(ROOT / "docs/KOONAFA_MICE_SEO_ARCHITECTURE.md", "\n".join(markdown) + "\n")


if __name__ == "__main__":
    rows = load_rows()
    build_pages(rows)
    add_editorial(document, DUBAI, file_for)
    add_guide(document, DUBAI, file_for)
    build_sitemap(rows)
    build_maps(rows)
