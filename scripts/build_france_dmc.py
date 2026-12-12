"""Publish the France B2B desk and its 99 topic pages."""
import csv
import re
from html import escape
from urllib.parse import urlencode

from build_gsa_network import breadcrumb, faq_entry, markup, network_nav
from build_uae_gsa import BASE, FOOTER, ROOT, link, update_block, write
from dmc_conversion import hero

HUB = "/gsa/india/france/"
LABEL = "France DMC in India"
CSS = "/global/representation/dmc-destinations/dmc.css"
JS = "/global/representation/dmc-destinations/conversion.js"
CLUSTERS = (
    ("France trade desk", "B2B partnerships, operator checks and land programmes"),
    ("MICE and corporate travel", "Incentives, conferences and event operations"),
    ("French destinations", "Regional ground handling and destination services"),
    ("Ground services", "Transfers, hotels, rail, tickets and meals"),
    ("Multi-country itineraries", "France and cross-border operating plans"),
    ("Specialist travel", "Private, family, student and special-interest trips"),
    ("India trade markets", "France briefs for agency buyers across India"),
    ("Planning guides", "Documentation, budgeting and practical trip logistics"),
    ("Supplier and itinerary comparisons", "Decisions to make before committing a quote"),
    ("India representation for French suppliers", "Market entry, roadshows and trade marketing"),
    ("France itinerary proposals", "Day-by-day programmes for agency quotes"),
)
SOURCES = {
    76: ("France-Visas guidance for India", "https://france-visas.gouv.fr/en/inde"),
    79: ("City of Paris visitor tax portal", "https://taxedesejour.paris.fr/"),
    85: ("SNCF Connect luggage conditions", "https://www.sncf-connect.com/en-en/help/transport-luggage"),
}
REPRESENTATION = {3, 7, 93, 94, 96, 97}


def render_directory(groups):
    sections = []
    for (title, intro), pages in zip(CLUSTERS, groups.values(), strict=True):
        cards = []
        for row in sorted(pages, key=lambda row: row["intent"] not in {"Commercial", "Transactional"}):
            cards.append(f'<li>{link(row["h1"], row["path"])}<p>{escape(row["tagline"])}</p></li>')
        sections.append(
            f'<section><h2>{title}</h2><p>{intro}.</p><ul class="france-topics">{"".join(cards)}</ul></section>'
        )
    return "".join(sections)


def render(row, groups):
    number = int(row["id"])
    route, title, description = row["path"], row["h1"], row["tagline"]
    url = BASE + route
    labels = {"/gsa/": "Global GSA Network", "/gsa/india/": "India", HUB: LABEL, route: title}
    nav, crumbs = breadcrumb(route, labels)
    graph = [crumbs]
    faq = faq_entry(row["faq_question"], row["faq_answer"])
    if number <= 15:
        graph.append({"@type": ["Organization", "TravelAgency"], "@id": BASE + "/#organization",
                      "name": "Koonafa Global", "url": BASE + "/", "email": "Hello@koonafa.com"})
    if 76 <= number <= 92:
        graph.append({"@type": "FAQPage", "mainEntity": [faq]})
    if number >= 98:
        graph.append({"@type": "TouristTrip", "name": title, "url": url, "description": row["brief"],
                      "offers": {"@type": "Offer", "url": url + "#fast-track",
                                 "description": "Custom agency proposal on request. Rates and availability are confirmed for the requested dates."}})
    if number == 1:
        related = render_directory(groups)
    else:
        peers = [peer for peer in groups[row["cluster"]] if peer["path"] not in {route, HUB}]
        related = ('<section><h2>Related France resources</h2><ul class="gsa-network-links">'
                   + "".join(f'<li>{link(peer["h1"], peer["path"])}</li>' for peer in peers) + '</ul></section>')
    source = f'<p>{link(*SOURCES[number])}</p>' if number in SOURCES else ""
    quote = hero(title, description, row["primary_keyword"], partner=number in REPRESENTATION)
    quote = quote.replace('placeholder="e.g. Thailand"', 'placeholder="e.g. Paris and Nice"')
    quote = quote.replace("Get Net B2B Tariff / Proposal ↗", "Request a B2B Proposal ↗")
    quote = quote.replace('<button type="button" data-dmc-next',
                          '<label>Brief details<input name="brief" maxlength="350" '
                          'placeholder="Dates, route, services or India sales objectives"></label>'
                          '<button type="button" data-dmc-next', 1)
    quote = quote.replace("Overseas DMC seeking India representation</label>",
                          "French supplier seeking India representation</label>")
    quote = quote.replace('https://wa.me/919172712982',
                          'https://wa.me/919172712982?' + urlencode({"text": f"Hello Koonafa Global, I have a B2B enquiry about {title}. {url}"}))
    pillar_link = f'<p>Explore all services at the {link(LABEL, HUB)} trade desk.</p>' if number != 1 else ""
    return f"""<!doctype html>
<html lang="en-IN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(row["seo_title"])}</title>
<meta name="description" content="{escape(description)}"><link rel="canonical" href="{url}">
<link rel="icon" href="/favicon.svg">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="/gsa/network.css"><link rel="stylesheet" href="{CSS}">
<link rel="stylesheet" href="/global-footer.css"><link rel="stylesheet" href="{HUB}france.css">
<script defer src="{JS}"></script>
{markup({"@context": "https://schema.org", "@graph": graph})}</head>
<body class="gsa-network france-dmc"><a class="gsa-network-skip" href="#main">Skip to content</a>
<header class="gsa-network-header">{link("Koonafa Global", "/")}{network_nav()}</header>
<main id="main">{nav}{quote}
<div class="gsa-network-content">
<section><h2>{"Choose your France trade brief" if number == 1 else "What to plan"}</h2><p>{escape(row["brief"])}</p>
{source}<details><summary>{escape(row["faq_question"])}</summary><p>{escape(row["faq_answer"])}</p></details>
{pillar_link}</section>
{related}
</div></main>{FOOTER}</body></html>
"""


def publish():
    with (ROOT / "config/france-keyword-map.tsv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file, delimiter="\t"))
    assert [int(row["id"]) for row in rows] == list(range(1, 101))
    for field in ("path", "primary_keyword", "h1", "seo_title", "tagline"):
        assert len({row[field].casefold() for row in rows}) == len(rows), field
    groups = {}
    for row in rows:
        assert row["path"].startswith(HUB) and len(row["seo_title"]) < 60 and len(row["h1"].split()) < 12
        if row["path"] != HUB:
            groups.setdefault(row["cluster"], []).append(row)
    for row in rows:
        write(ROOT / row["path"].strip("/") / "index.html", render(row, groups))

    urls = sorted(row["path"] for row in rows)
    sitemap = ROOT / "sitemap-gsa.xml"
    write(sitemap, update_block(sitemap.read_text(), "FRANCE DMC",
          "\n".join(f"<url><loc>{BASE}{route}</loc></url>" for route in urls), "</urlset>"))
    redirects = ROOT / "_redirects"
    document = redirects.read_text()
    rules = "\n".join(f"{alias} {route} 301" for route in urls for alias in (route.rstrip("/"), route + "index.html"))
    if "# FRANCE DMC START" in document:
        document = re.sub(r"# FRANCE DMC START\n.*?# FRANCE DMC END\n", "", document, flags=re.S)
    write(redirects, document.rstrip("\n") + "\n\n# FRANCE DMC START\n" + rules + "\n# FRANCE DMC END\n")

    teaser = ('<section class="gsa-network-content"><h2>France trade desk</h2>'
              f'<p>{link(LABEL, HUB)} · France ground services for Indian buyers and India representation for French suppliers.</p></section>')
    for directory in ("gsa", "gsa/india", "gsa/india/europe-dmc-representation"):
        file = ROOT / directory / "index.html"
        write(file, update_block(file.read_text(), "FRANCE TRADE DESK", teaser, "</main>"))


if __name__ == "__main__":
    publish()
