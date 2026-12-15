#!/usr/bin/env python3
"""Rebuild the body, metadata and structured data of the Global GSA hub (/gsa/).

Keeps the existing <header> menu, hreflang block, France trade-desk block and
shared footer; replaces the <main> content, SEO head tags and JSON-LD.
Idempotent. Run from the repo root *after* scripts/build_gsa_network.py:

    python3 scripts/build_gsa_hub.py

Keyword ownership for this page is documented in docs/GSA_HUB_KEYWORD_MAP.md.
"""
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "gsa" / "index.html"
BASE = "https://www.koonafa.com"
URL = BASE + "/gsa/"

TITLE = "Global GSA Network: Airline, Hotel & Cargo | Koonafa Global"
DESC = ("Appoint a GSA for airlines, cargo, hotels, DMCs and tourism boards. One network "
        "across the UAE, India, Saudi Arabia, Qatar and Oman, with clear mandates.")
KEYWORDS = ("global GSA network, general sales agent services, GSA representation, airline GSA, "
            "cargo GSSA, hotel representation, DMC representation, tourism board representation, "
            "GCC and India GSA, Koonafa Global")

MARKETS = [
    ("United Arab Emirates", "/gsa/uae/", "Dual-hub trade distribution for airlines, cargo and luxury hospitality.",
     [("Dubai", "/gsa/uae/dubai/"), ("Abu Dhabi", "/gsa/uae/abu-dhabi/"), ("Ras Al Khaimah", "/gsa/uae/ras-al-khaimah/")]),
    ("India", "/gsa/india/", "The deepest outbound and inbound trade network, with four metro desks and a deep library of service mandates.",
     [("Mumbai", "/gsa/india/mumbai/"), ("Delhi NCR", "/gsa/india/delhi-ncr/"),
      ("Bengaluru", "/gsa/india/bengaluru/"), ("Hyderabad", "/gsa/india/hyderabad/")]),
    ("Saudi Arabia", "/gsa/saudi-arabia/", "Vision 2030 tourism, pilgrimage and aviation growth from two city desks.",
     [("Riyadh", "/gsa/saudi-arabia/riyadh/"), ("Jeddah", "/gsa/saudi-arabia/jeddah/")]),
    ("Europe", "/gsa/europe/", "European DMCs, hotels and tourism boards represented to Indian trade buyers.",
     [("France", "/gsa/india/france/"), ("United Kingdom", "/global/representation/dmc-destinations/uk/"),
      ("Switzerland", "/global/representation/dmc-destinations/switzerland/")]),
    ("Qatar", "/gsa/qatar/", "A compact, high-value market for carriers, hotels and event principals.",
     [("Doha", "/gsa/qatar/doha/")]),
    ("Oman", "/gsa/oman/", "Boutique resorts, adventure and heritage products for GCC and Indian buyers.",
     [("Muscat", "/gsa/oman/muscat/")]),
]

MANDATES = [
    ("Passenger airline GSA", "Open a market without a branch: fares, agency activation and corporate accounts under agreed authority.",
     [("Airline GSA in Dubai", "/gsa/uae/dubai/airline-gsa/"), ("Airline GSA in India", "/gsa/india/airline-gsa/")]),
    ("Cargo GSSA", "Sell capacity lane by lane to forwarders, with cut-offs, commodities and settlement agreed up front.",
     [("Cargo GSSA in Dubai", "/gsa/uae/dubai/cargo-gssa/"), ("Cargo GSA in India", "/gsa/india/cargo-airline-gsa/")]),
    ("Hotel & resort representation", "Turn rates and room inventory into trade bookings from advisors, TMCs and wholesalers.",
     [("Hotel representation, Dubai", "/gsa/uae/dubai/hotel-representation/"), ("Hotel representation, India", "/gsa/india/hotel-representation/")]),
    ("DMC & tourism board", "Put bookable programmes and destination campaigns in front of qualified overseas buyers.",
     [("DMC representation, Dubai", "/gsa/uae/dubai/dmc-representation/"), ("Tourism board, India", "/gsa/india/tourism-board-representation/")]),
]

STEPS = [
    ("Scope the mandate", "Products, territory, target buyers, excluded accounts and revenue goals."),
    ("Set the authority", "Who can quote, negotiate, sign and settle. The principal keeps final approvals."),
    ("Activate the trade", "Qualify buyers, pitch quote-ready offers and move live accounts to proposal."),
    ("Report and scale", "Account-level pipeline and realised business, reviewed on a fixed cadence."),
]

GUIDES = [
    ("What is an airline GSA?", "/gsa/guides/what-is-an-airline-gsa/"),
    ("GSA vs GSSA in aviation", "/gsa/guides/gsa-vs-gssa-aviation/"),
    ("GSA vs branch office", "/gsa/guides/gsa-vs-branch-office/"),
    ("Airline GSA commission structure", "/gsa/guides/airline-gsa-commission-structure/"),
    ("Hotel representation fees", "/gsa/guides/hotel-representation-fees/"),
    ("IATA CASS cargo settlement", "/gsa/guides/iata-bsp-cass-compliance/"),
    ("Dubai vs Abu Dhabi GSA hub", "/gsa/guides/dubai-vs-abu-dhabi/"),
    ("All GSA guides", "/gsa/guides/"),
]

FAQ = [
    ("What is a GSA?",
     "A general sales agent (GSA) represents a principal such as an airline, hotel or destination in an agreed market. "
     "The mandate sets which sales, marketing and reporting activities the agent performs and which approvals stay with the principal."),
    ("What is the difference between a GSA and a GSSA?",
     "A GSA usually covers passenger sales. A GSSA, or general sales and service agent, is most often used in cargo and adds "
     "servicing duties such as booking handling and settlement support. Exact scope is set in the contract."),
    ("When is a GSA better than opening a branch office?",
     "A GSA suits principals who want to test demand, build trade distribution and limit fixed cost before committing to a local entity. "
     "Branches suit principals ready to carry local staff, licensing and operating responsibility."),
    ("Which industries use GSA representation?",
     "Passenger airlines, cargo carriers, hotels and resorts, DMCs, tourism boards, cruise lines, private aviation and travel technology providers all use "
     "representation mandates to reach trade buyers in markets they do not staff directly."),
    ("How do we start?",
     "Send your product, target buyers, current trade terms, launch timing and the authority you want the local desk to hold. "
     "We use that brief to scope the market, mandate and reporting."),
]

STATS = [("5", "Markets"), ("11", "City desks"), ("4", "Core mandate types"), ("19", "Decision guides")]


def a(label, href):
    return f'<a href="{href}">{escape(label)}</a>'


def build_main(france_block):
    hero = f"""<section class="gsa-hub-hero"><div class="gsa-hub-wrap">
<p class="gsa-hub-eyebrow">Koonafa Global / Representation network</p>
<h1>Global GSA Network</h1>
<p class="gsa-hub-punch">Local sales authority. Global reach. No branch required.</p>
<p class="gsa-hub-lead">Appoint a general sales agent for airlines, cargo, hotels, DMCs and tourism boards across the UAE, India, Saudi Arabia, Qatar and Oman.</p>
<div class="gsa-hub-cta"><a class="gsa-hub-btn" href="#gsa-start">Scope your mandate</a><a class="gsa-hub-btn gsa-hub-ghost" href="#gsa-markets">Choose a market</a></div>
<ul class="gsa-hub-stats" aria-label="Network at a glance">{''.join(f'<li><strong>{n}</strong><span>{escape(t)}</span></li>' for n, t in STATS)}</ul>
</div></section>"""

    what = f"""<section class="gsa-hub-section" id="what-is-a-gsa"><div class="gsa-hub-wrap gsa-hub-split">
<div><h2>What a GSA does for you</h2>
<p class="gsa-hub-answer"><strong>A GSA is an outsourced sales mandate.</strong> It represents your product to trade buyers in a market you do not staff, under authority you define and report against.</p></div>
<ul class="gsa-hub-points">
<li><strong>Local authority</strong>Agreed rights to prospect, quote and manage trade accounts.</li>
<li><strong>Asset-light entry</strong>Test demand and build distribution before a branch commitment.</li>
<li><strong>Principal control</strong>You set approval limits, KPIs and reporting cadence.</li>
</ul></div></section>"""

    mandates = ('<section class="gsa-hub-section gsa-hub-alt" id="gsa-mandates"><div class="gsa-hub-wrap"><h2>Four mandates. One network.</h2><div class="gsa-hub-grid">'
                + "".join(f'<article class="gsa-hub-card"><h3>{escape(t)}</h3><p>{escape(d)}</p><ul>'
                          + "".join(f"<li>{a(l, h)}</li>" for l, h in links) + "</ul></article>"
                          for t, d, links in MANDATES)
                + "</div></div></section>")

    markets = ('<section class="gsa-hub-section" id="gsa-markets"><div class="gsa-hub-wrap"><h2>Choose your market</h2><div class="gsa-hub-grid gsa-hub-markets">'
               + "".join(f'<article class="gsa-hub-card"><h3>{a(n, h)}</h3><p>{escape(d)}</p><p class="gsa-hub-desks">'
                         + " · ".join(a(l, u) for l, u in cities) + "</p></article>"
                         for n, h, d, cities in MARKETS)
               + "</div></div></section>")

    steps = ('<section class="gsa-hub-section gsa-hub-alt" id="gsa-how"><div class="gsa-hub-wrap"><h2>How a mandate works</h2><ol class="gsa-hub-steps">'
             + "".join(f"<li><strong>{escape(t)}</strong><span>{escape(d)}</span></li>" for t, d in STEPS)
             + "</ol></div></section>")

    guides = ('<section class="gsa-hub-section" id="gsa-guides"><div class="gsa-hub-wrap"><h2>Decision guides</h2>'
              '<ul class="gsa-hub-chips">' + "".join(f"<li>{a(l, h)}</li>" for l, h in GUIDES) + "</ul></div></section>")

    faq = ('<section class="gsa-hub-section gsa-hub-alt" id="gsa-faq"><div class="gsa-hub-wrap gsa-hub-faq"><h2>GSA questions, answered</h2>'
           + "".join(f"<details><summary>{escape(q)}</summary><p>{escape(ans)}</p></details>" for q, ans in FAQ)
           + "</div></section>")

    cta = ('<section class="gsa-hub-cta-band" id="gsa-start"><div class="gsa-hub-wrap"><div><h2>Turn a new market into an active pipeline.</h2>'
           "<p>Tell us what you sell, who you want to reach and when you plan to launch.</p></div>"
           '<a class="gsa-hub-btn" href="mailto:Hello@koonafa.com?subject=GSA%20mandate%20enquiry">Discuss a mandate</a></div></section>')

    crumbs = ('<nav class="gsa-network-crumbs" aria-label="GSA breadcrumb"><a href="/">Koonafa Global</a> / '
              '<span aria-current="page">Global GSA Network</span></nav>')
    return f'<main id="main" class="gsa-hub">{crumbs}{hero}{what}{mandates}{markets}{steps}{guides}{faq}{cta}{france_block}</main>'


def jsonld():
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "@id": URL + "#gsa-breadcrumbs", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Koonafa Global", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Global GSA Network", "item": URL}]},
        {"@type": "CollectionPage", "@id": URL + "#webpage", "url": URL, "name": TITLE, "description": DESC,
         "inLanguage": "en", "breadcrumb": {"@id": URL + "#gsa-breadcrumbs"},
         "isPartOf": {"@type": "WebSite", "name": "Koonafa Global", "url": BASE + "/"},
         "mainEntity": {"@type": "ItemList", "name": "GSA markets", "itemListElement": [
             {"@type": "ListItem", "position": i, "name": n, "url": BASE + h}
             for i, (n, h, _, _) in enumerate(MARKETS, 1)]}},
        {"@type": "Service", "@id": URL + "#service", "name": "GSA representation",
         "serviceType": "General sales agent representation for airlines, cargo, hotels, DMCs and tourism boards",
         "provider": {"@type": "Organization", "name": "Koonafa Global", "url": BASE + "/global", "email": "Hello@koonafa.com"},
         "areaServed": [{"@type": "Country", "name": n} for n in
                        ("United Arab Emirates", "India", "Saudi Arabia", "Qatar", "Oman")]},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in FAQ]},
    ]}


def main():
    html = FILE.read_text(encoding="utf-8")
    # head: text tags
    esc_t, esc_d = escape(TITLE), escape(DESC)
    html = re.sub(r"<title>.*?</title>", f"<title>{esc_t}</title>", html, count=1, flags=re.S)
    for pat, val in [(r'(<meta name="description" content=")[^"]*(")', esc_d),
                     (r'(<meta name="keywords" content=")[^"]*(")', escape(KEYWORDS)),
                     (r'(<meta property="og:title" content=")[^"]*(")', esc_t),
                     (r'(<meta property="og:description" content=")[^"]*(")', esc_d),
                     (r'(<meta name="twitter:title" content=")[^"]*(")', esc_t),
                     (r'(<meta name="twitter:description" content=")[^"]*(")', esc_d)]:
        html = re.sub(pat, lambda m, v=val: m.group(1) + v + m.group(2), html, count=1)
    # a global hub is not Dubai-specific
    html = re.sub(r'<meta name="geo\.(region|placename)"[^>]*>\s*', "", html)
    html = html.replace('<meta property="article:section" content="GSA Network">',
                        '<meta property="article:section" content="GSA Network">', 1)
    if "fonts.googleapis.com/css2" not in html:
        fonts = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
                 '<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">')
        html = html.replace('<link rel="icon" href="/favicon.svg">', fonts + '<link rel="icon" href="/favicon.svg">', 1)
    html = re.sub(r'<script type="application/ld\+json">.*?</script>',
                  lambda m: '<script type="application/ld+json">' + json.dumps(jsonld(), ensure_ascii=False) + "</script>",
                  html, count=1, flags=re.S)
    # body
    france = re.search(r"<!-- FRANCE TRADE DESK START -->.*?<!-- FRANCE TRADE DESK END -->", html, re.S)
    france_block = france.group(0) if france else ""
    new_main = build_main(france_block)
    html = re.sub(r"<main id=\"main\".*?</main>", lambda m: new_main, html, count=1, flags=re.S)
    FILE.write_text(html, encoding="utf-8")
    print("rebuilt gsa/index.html")


if __name__ == "__main__":
    main()
