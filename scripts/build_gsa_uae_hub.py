#!/usr/bin/env python3
"""Rebuild the body, metadata and structured data of the UAE GSA hub (/gsa/uae/).

Same pattern as build_gsa_hub.py / build_gsa_india_hub.py: keeps the hreflang
block, header and footer; replaces <main>, head SEO tags and JSON-LD. The full
service directory (Dubai, Abu Dhabi, Ras Al Khaimah) is generated from the
child pages' titles, so every page keeps a hub link. Idempotent; run after
scripts/build_gsa_network.py:

    python3 scripts/build_gsa_uae_hub.py

Keyword ownership: docs/GSA_UAE_KEYWORD_MAP.md.
"""
import json
import re
from html import escape, unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "gsa" / "uae" / "index.html"
BASE = "https://www.koonafa.com"
URL = BASE + "/gsa/uae/"
P = "/gsa/uae/"

TITLE = "UAE GSA Representation: Dubai & Abu Dhabi | Koonafa Global"
DESC = ("Appoint a GSA across the UAE: Dubai trade distribution, Abu Dhabi institutional buyers "
        "and Ras Al Khaimah resorts, or one dual-hub mandate.")
KEYWORDS = ("UAE GSA, GSA representation UAE, general sales agent UAE, airline GSA UAE, cargo GSSA UAE, "
            "hotel representation UAE, Dubai GSA, Abu Dhabi GSA, Ras Al Khaimah GSA, UAE travel trade, Koonafa Global")
IMG = (BASE + "/Dubai%20GSA%20Image%202.jpg", 1400, 867, "Dubai skyline with Burj Khalifa and Downtown towers at sunrise")

EMIRATES = [  # name, slug, best-for, key services [(label, slug)]
    ("Dubai", "dubai/", "Trade distribution at scale: agencies, TMCs, forwarders and wholesalers.",
     [("Airline GSA", "airline-gsa/"), ("Cargo GSSA", "cargo-gssa/"), ("Hotel representation", "hotel-representation/"),
      ("DMC representation", "dmc-representation/"), ("Tourism board marketing", "tourism-board-marketing/"),
      ("MICE representation", "mice-representation-agency-uae/")]),
    ("Abu Dhabi", "abu-dhabi/", "Institutional and government buyers, corporate travel and destination marketing.",
     [("Airline GSA", "airline-gsa/"), ("Cargo GSSA", "cargo-gssa/"), ("Hotel representation", "hotel-representation/"),
      ("DMC representation", "dmc-representation/"), ("Government travel GSA", "institutional-travel-procurement/"),
      ("MICE representation", "mice-representation/")]),
    ("Ras Al Khaimah", "ras-al-khaimah/", "Resort programmes, weddings, adventure and leisure group sales.",
     [("Resort representation", "hotel-representation/"), ("DMC representation", "dmc-representation-ras-al-khaimah/"),
      ("Destination marketing", "destination-marketing-ras-al-khaimah/"), ("Wedding buyouts", "destination-wedding-buyouts-ras-al-khaimah/"),
      ("Adventure tourism", "adventure-tourism-marketing-ras-al-khaimah/"), ("MICE representation", "mice-representation-ras-al-khaimah/")]),
]

UAE_WIDE = [
    ("Dual-hub UAE mandate", "Allocate responsibilities across Dubai and Abu Dhabi under one brief.", "dual-hub-representation/"),
    ("UAE cargo GSSA", "Assign lanes and forwarder accounts across DXB, DWC and AUH.", "cargo-gssa/"),
    ("Aviation & tourism GSA", "Aviation-linked destination outreach without implying airline appointment.", "aviation-and-tourism-gsa/"),
    ("Travel agency onboarding", "Register and activate the agencies that can sell your routes.", "agency-onboarding/"),
]

STEPS = [
    ("Scope the mandate", "Products, target buyers, excluded accounts and revenue goals for the UAE."),
    ("Split the hubs", "Decide what Dubai, Abu Dhabi and Ras Al Khaimah each own, and what stays central."),
    ("Activate the trade", "Agencies, TMCs, forwarders and institutional buyers qualified, pitched and followed up."),
    ("Report and scale", "Account-level pipeline and realised business on a fixed review cadence."),
]

GUIDES = [
    ("Dubai vs Abu Dhabi GSA hub", "/gsa/guides/dubai-vs-abu-dhabi/"),
    ("GSA vs GSSA in UAE aviation", "/gsa/guides/gsa-vs-gssa-aviation/"),
    ("UAE air freight market outlook", "/gsa/guides/uae-air-freight-market-outlook/"),
    ("IATA CASS cargo settlement", "/gsa/guides/iata-bsp-cass-compliance/"),
    ("Dubai airline GSA tender process", "/gsa/guides/dubai-airline-gsa-tender-process/"),
    ("Compare GSA companies in Dubai", "/gsa/guides/best-gsa-companies-in-dubai/"),
    ("Abu Dhabi outbound demand", "/gsa/guides/abu-dhabi-outbound-demand/"),
    ("Dubai outbound market evidence", "/gsa/guides/dubai-outbound-travel-market-evidence/"),
    ("All GSA guides", "/gsa/guides/"),
]

FAQ = [
    ("What does a GSA do in the UAE?",
     "A GSA represents a principal such as an airline, cargo carrier, hotel, DMC or tourism board to UAE travel trade buyers. "
     "The mandate defines the sales, marketing and reporting activities the agent performs and the approvals that stay with the principal."),
    ("Should we start in Dubai or Abu Dhabi?",
     "Choose by buyer. Dubai suits broad trade distribution through agencies, TMCs and forwarders; Abu Dhabi suits institutional, government and destination-led work. "
     "A dual-hub mandate can allocate each to the right desk under one brief."),
    ("Do we need a UAE entity to appoint a GSA?",
     "Not necessarily. A scoped mandate lets you build trade distribution before committing to a local entity. "
     "Licensing, tax and any ticketing or settlement authority depend on your structure and products, so confirm them with your advisors and, for airlines, the carrier and relevant parties."),
    ("What is the difference between a GSA and a GSSA?",
     "A GSA usually covers passenger sales. A GSSA, a general sales and service agent, is most often used in cargo and adds servicing duties. The exact scope is set in the contract."),
    ("How do we start?",
     "Send your product, target UAE buyers, current trade terms, launch timing and the authority you want the local desk to hold. We use that brief to scope the emirates, mandate and reporting."),
]


def a(label, href):
    return f'<a href="{href}">{escape(label)}</a>'


def title_of(path):
    t = re.search(r"<title>(.*?)</title>", path.read_text(encoding="utf-8"), re.S).group(1)
    return unescape(re.sub(r"\s*\|\s*Koonafa( Global)?\s*$", "", t)).strip()


def directory():
    out = {}
    for name, slug, _, _ in EMIRATES:
        rows = []
        for d in sorted((ROOT / "gsa" / "uae" / slug).iterdir()):
            f = d / "index.html"
            if d.is_dir() and f.is_file():
                rows.append((title_of(f), f"{P}{slug}{d.name}/"))
        out[name] = sorted(rows, key=lambda r: r[0].lower())
    return out


def build_main():
    dirs = directory()
    total = sum(len(v) for v in dirs.values())
    stats = [("3", "Emirate desks"), (str(total), "Service pages"), (str(len(UAE_WIDE)), "UAE-wide mandates"), ("19", "Decision guides")]
    hero = f"""<section class="gsa-hub-hero"><div class="gsa-hub-wrap">
<p class="gsa-hub-eyebrow">Koonafa Global / UAE desk</p>
<h1>GSA Representation in the UAE</h1>
<p class="gsa-hub-punch">One brief. Three emirates. Clear authority.</p>
<p class="gsa-hub-lead">Appoint a GSA for airlines, cargo, hotels, DMCs and tourism boards across Dubai, Abu Dhabi and Ras Al Khaimah, or run them as one dual-hub mandate.</p>
<div class="gsa-hub-cta"><a class="gsa-hub-btn" href="#gsa-start">Scope your UAE mandate</a><a class="gsa-hub-btn gsa-hub-ghost" href="#gsa-emirates">Compare emirates</a></div>
<ul class="gsa-hub-stats" aria-label="UAE desk at a glance">{''.join(f'<li><strong>{v}</strong><span>{escape(t)}</span></li>' for v, t in stats)}</ul>
</div></section>"""
    what = """<section class="gsa-hub-section" id="uae-gsa"><div class="gsa-hub-wrap gsa-hub-split">
<div><h2>What a UAE GSA does for you</h2>
<p class="gsa-hub-answer"><strong>A UAE GSA is an outsourced sales mandate for the Emirates' trade.</strong> It represents your product to buyers across Dubai, Abu Dhabi and Ras Al Khaimah, under authority you define and report against.</p></div>
<ul class="gsa-hub-points">
<li><strong>Reach</strong>Qualified access to agencies, TMCs, forwarders and institutional buyers.</li>
<li><strong>Split</strong>Give each emirate the scope that fits its buyers, or keep one central brief.</li>
<li><strong>Control</strong>You set approval limits, KPIs and reporting cadence.</li>
</ul></div></section>"""
    emirates = ('<section class="gsa-hub-section gsa-hub-alt" id="gsa-emirates"><div class="gsa-hub-wrap"><h2>Which emirate fits your mandate?</h2><div class="gsa-hub-grid">'
                + "".join(f'<article class="gsa-hub-card"><h3>{a(n, P + s)}</h3><p>{escape(d)}</p><ul>'
                          + "".join(f"<li>{a(l, P + s + c)}</li>" for l, c in links) + "</ul></article>"
                          for n, s, d, links in EMIRATES)
                + "</div></div></section>")
    wide = ('<section class="gsa-hub-section" id="gsa-uae-wide"><div class="gsa-hub-wrap"><h2>UAE-wide mandates</h2><div class="gsa-hub-grid">'
            + "".join(f'<article class="gsa-hub-card"><h3>{a(t, P + s)}</h3><p>{escape(d)}</p></article>' for t, d, s in UAE_WIDE)
            + f'</div><details class="gsa-hub-all"><summary>Browse all {total} UAE service pages</summary>'
            + "".join(f"<h3>{escape(n)}</h3><ul class=\"gsa-network-links\">" + "".join(f"<li>{a(l, h)}</li>" for l, h in rows) + "</ul>"
                      for n, rows in dirs.items())
            + "</details></div></section>")
    steps = ('<section class="gsa-hub-section gsa-hub-alt" id="gsa-how"><div class="gsa-hub-wrap"><h2>How a UAE mandate works</h2><ol class="gsa-hub-steps">'
             + "".join(f"<li><strong>{escape(t)}</strong><span>{escape(d)}</span></li>" for t, d in STEPS) + "</ol></div></section>")
    guides = ('<section class="gsa-hub-section" id="gsa-guides"><div class="gsa-hub-wrap"><h2>Decision guides</h2><ul class="gsa-hub-chips">'
              + "".join(f"<li>{a(l, h)}</li>" for l, h in GUIDES) + "</ul></div></section>")
    faq = ('<section class="gsa-hub-section gsa-hub-alt" id="gsa-faq"><div class="gsa-hub-wrap gsa-hub-faq"><h2>UAE GSA questions, answered</h2>'
           + "".join(f"<details><summary>{escape(q)}</summary><p>{escape(ans)}</p></details>" for q, ans in FAQ) + "</div></section>")
    cta = ('<section class="gsa-hub-cta-band" id="gsa-start"><div class="gsa-hub-wrap"><div><h2>Turn the UAE into an active pipeline.</h2>'
           "<p>Tell us what you sell, who you want to reach and when you plan to launch.</p></div>"
           '<a class="gsa-hub-btn" href="/gsa/uae/request-a-proposal/">Request a UAE proposal</a></div></section>')
    crumbs = ('<nav class="gsa-network-crumbs" aria-label="GSA breadcrumb"><a href="/">Koonafa Global</a> / '
              '<a href="/gsa/">Global GSA Network</a> / <span aria-current="page">United Arab Emirates</span></nav>')
    return f'<main id="main" class="gsa-hub">{crumbs}{hero}{what}{emirates}{wide}{steps}{guides}{faq}{cta}</main>'


def seo_block():
    t, d = escape(TITLE), escape(DESC)
    img, w, h, alt = IMG
    return "\n".join([
        f'<meta name="description" content="{d}">',
        f'<meta name="keywords" content="{escape(KEYWORDS)}">',
        '<meta name="robots" content="index,follow,max-image-preview:large">',
        '<meta name="author" content="Koonafa Global">',
        '<meta name="geo.region" content="AE">',
        '<meta property="og:type" content="website">',
        '<meta property="og:site_name" content="Koonafa Global">',
        '<meta property="og:locale" content="en_GB">',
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
            {"@type": "ListItem", "position": 3, "name": "United Arab Emirates", "item": URL}]},
        {"@type": "CollectionPage", "@id": URL + "#webpage", "url": URL, "name": TITLE, "description": DESC, "inLanguage": "en",
         "breadcrumb": {"@id": URL + "#gsa-breadcrumbs"},
         "isPartOf": {"@type": "WebSite", "name": "Koonafa Global", "url": BASE + "/"},
         "mainEntity": {"@type": "ItemList", "name": "UAE GSA emirate desks", "itemListElement": [
             {"@type": "ListItem", "position": i, "name": n + " GSA representation", "url": URL + s}
             for i, (n, s, _, _) in enumerate(EMIRATES, 1)]}},
        {"@type": "Service", "@id": URL + "#service", "name": "GSA representation in the UAE",
         "serviceType": "General sales agent representation for airlines, cargo carriers, hotels, DMCs and tourism boards",
         "provider": {"@type": "Organization", "name": "Koonafa Global", "url": BASE + "/global", "email": "Hello@koonafa.com"},
         "areaServed": {"@type": "Country", "name": "United Arab Emirates"}},
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in FAQ]},
    ]}


def main():
    html = FILE.read_text(encoding="utf-8")
    head_end = html.index("</head>")
    head, rest = html[:head_end], html[head_end:]
    head = re.sub(r"<title>.*?</title>\s*", "", head, flags=re.S)
    head = re.sub(r'<meta\s+name="(?:description|keywords|robots|author|geo\.region|geo\.placename)"[^>]*>\s*', "", head)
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
    new_main = build_main()
    out = re.sub(r"<main id=\"main\".*?</main>", lambda m: new_main, out, count=1, flags=re.S)
    FILE.write_text(out, encoding="utf-8")
    print("rebuilt gsa/uae/index.html")


if __name__ == "__main__":
    main()
