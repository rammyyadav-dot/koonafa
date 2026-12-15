#!/usr/bin/env python3
"""Rebuild the body, metadata and structured data of the India GSA hub (/gsa/india/).

Same pattern as scripts/build_gsa_hub.py: keeps the hreflang block, header,
France trade-desk block and footer; replaces <main>, head SEO tags and JSON-LD.
The full service directory is preserved (inside a <details>) so no service page
loses its link from the hub. Idempotent; run after scripts/build_gsa_network.py:

    python3 scripts/build_gsa_india_hub.py

Keyword ownership: docs/GSA_INDIA_KEYWORD_MAP.md.
"""
import json
import re
from html import escape, unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "gsa" / "india" / "index.html"
BASE = "https://www.koonafa.com"
URL = BASE + "/gsa/india/"
P = "/gsa/india/"

TITLE = "India GSA Representation: Airline & Hotel | Koonafa Global"
DESC = ("Reach Indian travel trade without a local office. GSA representation in India for airlines, hotels, "
        "DMCs, cruise lines and tourism boards across four metros.")
KEYWORDS = ("GSA India, general sales agent India, GSA representation India, airline GSA India, hotel representation India, "
            "DMC representation India, tourism board representation India, travel trade India, Koonafa Global")
IMG = (BASE + "/og-image.jpg", 1200, 630, "Koonafa Global hospitality and tourism representation")

CITIES = [
    ("Mumbai", "mumbai/", "Airline, hotel, DMC, event and wedding-tourism desks."),
    ("Delhi NCR", "delhi-ncr/", "Airline, corporate TMC, DMC, hotel and tourism-board desks."),
    ("Bengaluru", "bengaluru/", "Airline and travel-tech SaaS desks."),
    ("Hyderabad", "hyderabad/", "Cargo GSSA and hotel representation desks."),
]

# (family, outcome, [(label, slug)])
FAMILIES = [
    ("Airlines & aviation", "Passenger, cargo and private-aviation mandates sold through Indian agencies and corporates.",
     [("Airline GSA", "airline-gsa/"), ("Passenger airline GSA", "passenger-airline-gsa/"), ("Air cargo GSA", "cargo-airline-gsa/"),
      ("Charter flight GSA", "charter-flight-gsa/"), ("Private aviation", "private-aviation-representation/")]),
    ("Hotels & resorts", "Rates and inventory turned into bookings from advisors, TMCs and wholesalers.",
     [("Hotel representation", "hotel-representation/"), ("Luxury hotel GSA", "luxury-hotel-gsa/"),
      ("Boutique hotels", "boutique-hotel-representation/"), ("Resort sales office", "resort-sales-office/")]),
    ("Wholesale & distribution", "Bedbank, OTA and API supply placed with the buyers who resell it.",
     [("Bedbank representation", "bedbank-representation/"), ("Hotel wholesale distribution", "hotel-wholesale-distribution/"),
      ("OTA inventory distribution", "ota-inventory-distribution/"), ("Hotel API distribution", "hotel-api-distribution/")]),
    ("DMCs & destinations", "Overseas ground partners introduced to qualified Indian outbound sellers.",
     [("Overseas DMC representation", "dmc-representation/"), ("Europe DMC", "europe-dmc-representation/"),
      ("Dubai DMC", "middle-east-dmc-representation/"), ("Southeast Asia DMC", "southeast-asia-dmc-representation/"),
      ("France DMC", "france/")]),
    ("Tourism boards & marketing", "Destination campaigns, FAM trips and trade PR aimed at the Indian market.",
     [("Tourism board representation", "tourism-board-representation/"), ("Destination marketing agency", "destination-marketing-agency/"),
      ("FAM trip management", "destination-fam-trips/"), ("Tourism trade PR", "tourism-trade-pr/")]),
    ("MICE & corporate travel", "Venues, incentives and corporate programmes pitched to Indian planners and TMCs.",
     [("MICE representation", "mice-representation/"), ("MICE roadshows", "mice-roadshows/"),
      ("Corporate travel GSA", "corporate-travel-gsa/"), ("TMC representation", "tmc-representation/")]),
    ("Cruise", "Ocean, river and expedition cruise sold through agent advisors.",
     [("Cruise GSA", "cruise-gsa/"), ("River cruise GSA", "river-cruise-gsa/"),
      ("Luxury cruise distribution", "luxury-cruise-distribution/"), ("Expedition cruise", "expedition-cruise/")]),
    ("Attractions & experiences", "Theme parks, shows and adventure products with dated inventory for the trade.",
     [("Theme park GSA", "theme-park-gsa/"), ("Attraction ticket distribution", "attraction-ticket-distributor/"),
      ("Shows & entertainment", "shows-entertainment-ticketing/"), ("Adventure tourism", "adventure-tourism-representation/")]),
    ("Mobility & luxury", "Transfers, rental, rail and yacht products packaged for outbound itineraries.",
     [("Chauffeur & transfers", "chauffeur-service-gsa/"), ("Car rental GSA", "car-rental-gsa/"),
      ("Rail & mobility passes", "rail-mobility-representation/"), ("Yacht charter", "yacht-charter-representation/")]),
    ("Weddings, safari & travel tech", "High-value niches and software that need specialist introductions.",
     [("Destination wedding GSA", "destination-wedding-gsa/"), ("Luxury safari lodges", "luxury-safari-lodges/"),
      ("Sports tourism", "sports-tourism-representation/"), ("Travel technology", "travel-technology-representation/")]),
]

STEPS = [
    ("Scope the mandate", "Products, target buyers, excluded accounts and revenue goals for India."),
    ("Choose the metros", "Mumbai, Delhi NCR, Bengaluru and Hyderabad each reach different buyers."),
    ("Activate the trade", "Agents, TMCs, OTAs and wholesalers qualified, pitched and followed up."),
    ("Report and scale", "Account-level pipeline and realised business on a fixed review cadence."),
]

GUIDES = [
    ("What is an airline GSA?", "/gsa/guides/what-is-an-airline-gsa/"),
    ("Airline GSA commission structure", "/gsa/guides/airline-gsa-commission-structure/"),
    ("Hotel representation fees", "/gsa/guides/hotel-representation-fees/"),
    ("DMC representation contract", "/gsa/guides/dmc-representation-contract/"),
    ("Tourism board trade training", "/gsa/guides/tourism-board-trade-training/"),
    ("Destination co-op marketing", "/gsa/guides/destination-coop-marketing/"),
    ("All GSA guides", "/gsa/guides/"),
]

FAQ = [
    ("What does a GSA do in India?",
     "A GSA in India represents a foreign principal such as an airline, hotel, DMC, cruise line or tourism board to Indian travel trade buyers. "
     "The mandate defines which sales, marketing and reporting activities the agent performs and which approvals stay with the principal."),
    ("Do we need a local office to sell in India?",
     "Not necessarily. A scoped GSA mandate lets you build trade distribution and test demand before committing to a local entity. "
     "Entity, tax and regulatory requirements depend on your structure and products, so confirm them with your advisors."),
    ("Which Indian cities should we cover first?",
     "Start with the metro that matches your buyers: Mumbai and Delhi NCR for most trade and corporate demand, Bengaluru for technology-led corporate travel, "
     "and Hyderabad for selected cargo and hotel mandates. A national brief can cover several metros."),
    ("How are GSA fees structured?",
     "Structures commonly combine a retainer, commission or a hybrid. The exact model, targets and reporting are set in the contract and depend on the product and scope."),
    ("How do we start?",
     "Send your product, target Indian buyers, current trade terms, launch timing and the authority you want the India desk to hold. "
     "We use that brief to scope coverage, metros and reporting."),
]


def a(label, href):
    return f'<a href="{href}">{escape(label)}</a>'


def directory(html):
    """All service links currently on the page (works on old and rebuilt files)."""
    seen, rows = set(), []
    city_slugs = {c[1] for c in CITIES}
    for href, label in re.findall(r'<a href="(/gsa/india/[^"/]+/)">([^<]+)</a>', html):
        slug = href[len(P):]
        if slug in city_slugs or slug in seen:
            continue
        seen.add(slug)
        rows.append((unescape(label), href))
    return sorted(rows, key=lambda r: r[0].lower())


def build_main(html, france_block):
    rows = directory(html)
    n = len(rows)
    stats = [(str(len(CITIES)), "Metro desks"), (str(len(FAMILIES)), "Service families"),
             (f"{n}", "Service pages"), ("19", "Decision guides")]
    hero = f"""<section class="gsa-hub-hero"><div class="gsa-hub-wrap">
<p class="gsa-hub-eyebrow">Koonafa Global / India desk</p>
<h1>GSA Representation in India</h1>
<p class="gsa-hub-punch">Indian trade access. Local follow-through. No office required.</p>
<p class="gsa-hub-lead">Put your airline, hotel, DMC, cruise line or destination in front of Indian agents, TMCs, OTAs and wholesalers from desks in four metros.</p>
<div class="gsa-hub-cta"><a class="gsa-hub-btn" href="#gsa-start">Scope your India mandate</a><a class="gsa-hub-btn gsa-hub-ghost" href="#gsa-services">Browse services</a></div>
<ul class="gsa-hub-stats" aria-label="India desk at a glance">{''.join(f'<li><strong>{v}</strong><span>{escape(t)}</span></li>' for v, t in stats)}</ul>
</div></section>"""
    what = """<section class="gsa-hub-section" id="india-gsa"><div class="gsa-hub-wrap gsa-hub-split">
<div><h2>What an India GSA does for you</h2>
<p class="gsa-hub-answer"><strong>An India GSA is an outsourced sales mandate for Indian trade.</strong> It represents your product to buyers you do not staff for, under authority you define and report against.</p></div>
<ul class="gsa-hub-points">
<li><strong>Reach</strong>Qualified access to agents, TMCs, OTAs and wholesalers across metros.</li>
<li><strong>Speed</strong>Test demand and build distribution before committing to a local entity.</li>
<li><strong>Control</strong>You set approval limits, KPIs and reporting cadence.</li>
</ul></div></section>"""
    cities = ('<section class="gsa-hub-section gsa-hub-alt" id="gsa-cities"><div class="gsa-hub-wrap"><h2>Four metro desks</h2><div class="gsa-hub-grid">'
              + "".join(f'<article class="gsa-hub-card"><h3>{a(n_, P + s)}</h3><p>{escape(d)}</p></article>' for n_, s, d in CITIES)
              + "</div></div></section>")
    services = ('<section class="gsa-hub-section" id="gsa-services"><div class="gsa-hub-wrap"><h2>What we represent in India</h2><div class="gsa-hub-grid">'
                + "".join(f'<article class="gsa-hub-card"><h3>{escape(t)}</h3><p>{escape(d)}</p><ul>'
                          + "".join(f"<li>{a(l, P + s)}</li>" for l, s in links) + "</ul></article>"
                          for t, d, links in FAMILIES)
                + f'</div><details class="gsa-hub-all"><summary>Browse all {n} India service pages</summary><ul class="gsa-network-links">'
                + "".join(f"<li>{a(l, h)}</li>" for l, h in rows) + "</ul></details></div></section>")
    steps = ('<section class="gsa-hub-section gsa-hub-alt" id="gsa-how"><div class="gsa-hub-wrap"><h2>How an India mandate works</h2><ol class="gsa-hub-steps">'
             + "".join(f"<li><strong>{escape(t)}</strong><span>{escape(d)}</span></li>" for t, d in STEPS) + "</ol></div></section>")
    guides = ('<section class="gsa-hub-section" id="gsa-guides"><div class="gsa-hub-wrap"><h2>Decision guides</h2><ul class="gsa-hub-chips">'
              + "".join(f"<li>{a(l, h)}</li>" for l, h in GUIDES) + "</ul></div></section>")
    faq = ('<section class="gsa-hub-section gsa-hub-alt" id="gsa-faq"><div class="gsa-hub-wrap gsa-hub-faq"><h2>India GSA questions, answered</h2>'
           + "".join(f"<details><summary>{escape(q)}</summary><p>{escape(ans)}</p></details>" for q, ans in FAQ) + "</div></section>")
    cta = ('<section class="gsa-hub-cta-band" id="gsa-start"><div class="gsa-hub-wrap"><div><h2>Turn India into an active pipeline.</h2>'
           "<p>Tell us what you sell, who you want to reach in India and when you plan to launch.</p></div>"
           '<a class="gsa-hub-btn" href="mailto:Hello@koonafa.com?subject=India%20GSA%20mandate%20enquiry">Discuss a mandate</a></div></section>')
    crumbs = ('<nav class="gsa-network-crumbs" aria-label="GSA breadcrumb"><a href="/">Koonafa Global</a> / '
              '<a href="/gsa/">Global GSA Network</a> / <span aria-current="page">India</span></nav>')
    return f'<main id="main" class="gsa-hub">{crumbs}{hero}{what}{cities}{services}{steps}{guides}{faq}{cta}{france_block}</main>'


def seo_block():
    t, d = escape(TITLE), escape(DESC)
    img, w, h, alt = IMG
    return "\n".join([
        f'<meta name="description" content="{d}">',
        f'<meta name="keywords" content="{escape(KEYWORDS)}">',
        '<meta name="robots" content="index,follow,max-image-preview:large">',
        '<meta name="author" content="Koonafa Global">',
        '<meta name="geo.region" content="IN">',
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="Koonafa Global">',
        '<meta property="og:locale" content="en_IN">',
        f'<meta property="og:title" content="{t}">',
        f'<meta property="og:description" content="{d}">',
        f'<meta property="og:url" content="{URL}">',
        f'<meta property="og:image" content="{img}">',
        f'<meta property="og:image:width" content="{w}">',
        f'<meta property="og:image:height" content="{h}">',
        f'<meta property="og:image:alt" content="{escape(alt)}">',
        '<meta property="article:section" content="GSA Network">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{t}">',
        f'<meta name="twitter:description" content="{d}">',
        f'<meta name="twitter:image" content="{img}">',
        f'<meta name="twitter:image:alt" content="{escape(alt)}">',
    ])


def jsonld():
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "@id": URL + "#gsa-breadcrumbs", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Koonafa Global", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Global GSA Network", "item": BASE + "/gsa/"},
            {"@type": "ListItem", "position": 3, "name": "India", "item": URL}]},
        {"@type": "CollectionPage", "@id": URL + "#webpage", "url": URL, "name": TITLE, "description": DESC, "inLanguage": "en-IN",
         "breadcrumb": {"@id": URL + "#gsa-breadcrumbs"},
         "isPartOf": {"@type": "WebSite", "name": "Koonafa Global", "url": BASE + "/"},
         "mainEntity": {"@type": "ItemList", "name": "India GSA metro desks", "itemListElement": [
             {"@type": "ListItem", "position": i, "name": n + " GSA representation", "url": URL + s}
             for i, (n, s, _) in enumerate(CITIES, 1)]}},
        {"@type": "Service", "@id": URL + "#service", "name": "GSA representation in India",
         "serviceType": "General sales agent representation for airlines, hotels, DMCs, cruise lines and tourism boards",
         "provider": {"@type": "Organization", "name": "Koonafa Global", "url": BASE + "/global", "email": "Hello@koonafa.com"},
         "areaServed": {"@type": "Country", "name": "India"}},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in FAQ]},
    ]}


def main():
    html = FILE.read_text(encoding="utf-8")
    new_main_src = html  # directory() reads the current page
    france = re.search(r"<!-- FRANCE TRADE DESK START -->.*?<!-- FRANCE TRADE DESK END -->", html, re.S)
    main_html = build_main(new_main_src, france.group(0) if france else "")
    # head: drop old SEO tags, write fresh ones
    head_end = html.index("</head>")
    head, rest = html[:head_end], html[head_end:]
    head = re.sub(r"<title>.*?</title>\s*", "", head, flags=re.S)
    head = re.sub(r'<meta\s+name="(?:description|keywords|robots|author|geo\.region)"[^>]*>\s*', "", head)
    head = re.sub(r'<meta\s+property="(?:og|article):[^"]*"[^>]*>\s*', "", head)
    head = re.sub(r'<meta\s+name="twitter:[^"]*"[^>]*>\s*', "", head)
    vp = re.search(r'<meta name="viewport"[^>]*>\s*', head)
    head = head[: vp.end()] + f"<title>{escape(TITLE)}</title>\n" + seo_block() + "\n" + head[vp.end():]
    if "fonts.googleapis.com/css2" not in head:
        fonts = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
                 '<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">')
        head = head.replace('<link rel="icon" href="/favicon.svg">', fonts + '<link rel="icon" href="/favicon.svg">', 1)
    head = re.sub(r'<script type="application/ld\+json">.*?</script>',
                  lambda m: '<script type="application/ld+json">' + json.dumps(jsonld(), ensure_ascii=False) + "</script>",
                  head, count=1, flags=re.S)
    out = head + rest
    out = re.sub(r"<main id=\"main\".*?</main>", lambda m: main_html, out, count=1, flags=re.S)
    FILE.write_text(out, encoding="utf-8")
    print("rebuilt gsa/india/index.html")


if __name__ == "__main__":
    main()
