#!/usr/bin/env python3
"""Build the Europe GSA hub (/gsa/europe/).

Same pattern as build_gsa_uae_hub.py, but the page is created from the UAE hub's
shell (header, footer, stylesheets) because it does not exist yet. The Europe
directory is a curated list of existing Europe pages (France, UK, Switzerland,
Italy, Spain, Nordics, Croatia, hotel representation) read from their own
<title> tags, so labels never drift. Idempotent:

    python3 scripts/build_gsa_europe_hub.py

Keyword ownership: docs/GSA_EUROPE_KEYWORD_MAP.md.
"""
import json
import re
from html import escape, unescape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FILE = ROOT / "gsa" / "europe" / "index.html"
SHELL = ROOT / "gsa" / "uae" / "index.html"
BASE = "https://www.koonafa.com"
URL = BASE + "/gsa/europe/"

TITLE = "Europe GSA Representation: DMC & Hotels | Koonafa Global"
DESC = ("Appoint a GSA for Europe: DMCs, hotels, attractions and tourism boards "
        "represented to Indian trade buyers across France, the UK, Switzerland and more.")
KEYWORDS = ("Europe GSA, Europe representation company, Europe tourism representation, Europe DMC representation, "
            "Europe hotel representation, Europe tourism board representation India, general sales agent Europe, Koonafa Global")
IMG = (BASE + "/og-image.jpg", 1200, 630, "Koonafa Global representation for European travel suppliers")

DR = "/global/representation/dmc-destinations/"
HR = "/global/representation/hotel-and-hospitality-rep/"
FR = "/gsa/india/france/"

# country desks: (name, hub path, note, [(label, path)])
COUNTRIES = [
    ("France", FR, "Paris, the Riviera, Alps and wine regions for Indian groups, honeymooners and MICE.",
     [("Paris DMC", FR + "paris-dmc-in-india/"), ("French Riviera DMC", FR + "french-riviera-dmc-in-india/"),
      ("France MICE DMC", FR + "france-mice-dmc-in-india/"), ("Tourism board roadshows", FR + "india-roadshows-sales-missions-for-french-tourism-boards/")]),
    ("United Kingdom", DR + "uk/", "London, Scotland and heritage trails with strong Indian family and MICE demand.",
     [("London DMC", DR + "london/"), ("Scotland DMC", DR + "uk/scotland-dmc-in-india/"),
      ("UK hotel representation", HR + "hotel-representation-uk/"), ("UK tourism roadshows", DR + "uk/india-roadshows-sales-missions-for-uk-tourism/")]),
    ("Switzerland", DR + "switzerland/", "Alpine rail, honeymoon and family travel, the highest-intent Europe product from India.",
     [("DACH hotel representation", HR + "hotel-representation-germany-austria-switzerland/"),
      ("France and Switzerland combined", FR + "france-switzerland-dmc-in-india/"),
      ("Honeymoon comparison: France vs Switzerland", FR + "france-vs-switzerland-for-indian-honeymooners/")]),
    ("Italy and Spain", DR + "italy/", "Classic Europe circuits and city breaks sold as part of multi-country itineraries.",
     [("Spain DMC", DR + "spain/"), ("France, Spain and Portugal", FR + "france-spain-portugal-dmc-in-india/"),
      ("France, Italy and Switzerland", FR + "france-italy-switzerland-dmc-in-india/")]),
    ("Nordics and Iceland", DR + "scandinavia/", "Northern lights, fjords and nature-led trips for premium Indian travellers.",
     [("Norway DMC", DR + "norway/"), ("Iceland DMC", DR + "iceland/"), ("UK and Nordic combined", DR + "uk/uk-scandinavia-nordic-dmc-in-india/")]),
    ("Croatia", DR + "croatia/", "Coast, islands and cruise-adjacent travel for newer Europe repeaters.", []),
]

MANDATES = [
    ("Multi-country Europe DMC", "One brief across several countries for Indian agents and tour operators.", "/gsa/india/europe-dmc-representation/"),
    ("Hotel and resort representation", "Trade, corporate and wedding sales for European hotels.", "/gsa/india/hotel-representation/"),
    ("Tourism board representation", "India marketing, roadshows and fam trips for European destinations.", "/gsa/india/tourism-board-representation/"),
    ("Attractions and rail passes", "Ticketing, theme parks and rail products sold through the trade.", "/gsa/india/attraction-ticket-distributor/"),
]

STEPS = [
    ("Scope the mandate", "Countries, products, target buyers and the revenue you want from Indian and wider trade."),
    ("Choose the desk", "Match each country or product to the right desk, or keep one central Europe brief."),
    ("Activate the trade", "Agents, TMCs, wedding and MICE planners qualified, trained and followed up."),
    ("Report and scale", "Account-level pipeline and realised business on a fixed review cadence."),
]

GUIDES = [
    ("Europe DMC in India", "/gsa/india/europe-dmc-representation/"),
    ("France DMC in India", FR),
    ("How French hotels enter the Indian market", FR + "how-french-hotels-can-enter-the-indian-outbound-market/"),
    ("Indian outbound insights for French suppliers", FR + "indian-outbound-travel-market-insights-for-french-suppliers/"),
    ("Indian outbound insights for UK suppliers", DR + "uk/indian-outbound-travel-market-insights-for-uk-suppliers/"),
    ("Direct DMC vs online bedbanks", FR + "direct-france-dmc-vs-online-b2b-bedbanks/"),
    ("Schengen visa help for Indian agents", FR + "france-schengen-visa-assistance-for-indian-travel-agents/"),
    ("All GSA guides", "/gsa/guides/"),
]

FAQ = [
    ("What does a Europe GSA do?",
     "A Europe GSA represents a European supplier such as a DMC, hotel, attraction or tourism board to travel trade buyers in a target market. "
     "The mandate defines the sales, marketing and reporting activities, and the approvals that stay with the principal."),
    ("Which markets do you represent European suppliers to?",
     "Our deepest network is India, where we run metro desks and a large library of service mandates. We also work with Gulf buyers through our UAE desk. "
     "We scope each market separately so targets and reporting stay clear."),
    ("Should we appoint one Europe mandate or one per country?",
     "That depends on your product. A single DMC or hotel group with several countries often benefits from one brief, while a tourism board or attraction usually wants a country-specific plan. "
     "We scope the split with you before any outreach."),
    ("How is a GSA different from a bedbank or aggregator?",
     "A bedbank or aggregator lists your product for resale. A GSA builds relationships, trains agents and manages accounts for you, so buyers choose you rather than only finding you."),
    ("How do we start?",
     "Send your countries and products, target buyers, current trade terms, launch timing and the authority you want the local desk to hold. We use that brief to scope countries, mandate and reporting."),
]


def a(label, href):
    return f'<a href="{href}">{escape(label)}</a>'


def title_of(href):
    f = ROOT / href.strip("/") / "index.html"
    assert f.is_file(), href
    t = re.search(r"<title>(.*?)</title>", f.read_text(encoding="utf-8"), re.S).group(1)
    return unescape(re.sub(r"\s*[|–-]\s*Koonafa( Global)?\s*$", "", t)).strip()


def check_links():
    hrefs = [h for _, h, _, ls in COUNTRIES for h in [h] + [x[1] for x in ls]] + [m[2] for m in MANDATES] + [g[1] for g in GUIDES]
    missing = [h for h in hrefs if not (ROOT / h.strip("/") / "index.html").is_file()]
    if missing:
        raise SystemExit("missing link targets: %r" % missing)


def directory():
    seen, out = set(), []
    for name, hub, _, links in COUNTRIES:
        rows = []
        for h in [hub] + [h for _, h in links]:
            if h not in seen:
                seen.add(h)
                rows.append((title_of(h), h))
        out.append((name, rows))
    return out


def build_main():
    check_links()
    dirs = directory()
    total = sum(len(r) for _, r in dirs)
    stats = [(str(len(COUNTRIES)), "Country desks"), (str(total), "Europe pages"), (str(len(MANDATES)), "Core mandates"), ("2", "Source markets")]
    crumbs = ('<nav class="gsa-network-crumbs" aria-label="GSA breadcrumb"><a href="/">Koonafa Global</a> / '
              '<a href="/gsa/">Global GSA Network</a> / <span aria-current="page">Europe</span></nav>')
    hero = f"""<section class="gsa-hub-hero"><div class="gsa-hub-wrap">
<p class="gsa-hub-eyebrow">Koonafa Global / Europe desk</p>
<h1>GSA Representation for Europe</h1>
<p class="gsa-hub-punch">European product. Indian demand. One accountable desk.</p>
<p class="gsa-hub-lead">Appoint a GSA for European DMCs, hotels, attractions and tourism boards, and reach the Indian trade buyers who send groups, honeymooners and corporate events.</p>
<div class="gsa-hub-cta"><a class="gsa-hub-btn" href="#gsa-start">Scope your Europe mandate</a><a class="gsa-hub-btn gsa-hub-ghost" href="#gsa-countries">Compare countries</a></div>
<ul class="gsa-hub-stats" aria-label="Europe desk at a glance">{''.join(f'<li><strong>{v}</strong><span>{escape(t)}</span></li>' for v, t in stats)}</ul>
</div></section>"""
    what = """<section class="gsa-hub-section" id="europe-gsa"><div class="gsa-hub-wrap gsa-hub-split">
<div><h2>What a Europe GSA does for you</h2>
<p class="gsa-hub-answer"><strong>A Europe GSA is an outsourced sales mandate for European suppliers.</strong> It represents your product to travel trade buyers in your target markets, under authority you define and report against.</p></div>
<ul class="gsa-hub-points">
<li><strong>Reach</strong>Qualified access to agents, TMCs, wedding and MICE planners.</li>
<li><strong>Fit</strong>Positioning built around what Indian buyers actually book in Europe.</li>
<li><strong>Control</strong>You set approval limits, KPIs and reporting cadence.</li>
</ul></div></section>"""
    countries = ('<section class="gsa-hub-section gsa-hub-alt" id="gsa-countries"><div class="gsa-hub-wrap"><h2>Which country desk fits your product?</h2><div class="gsa-hub-grid">'
                 + "".join(f'<article class="gsa-hub-card"><h3>{a(n, h)}</h3><p>{escape(d)}</p>'
                           + ("<ul>" + "".join(f"<li>{a(l, p)}</li>" for l, p in ls) + "</ul>" if ls else "") + "</article>"
                           for n, h, d, ls in COUNTRIES)
                 + "</div></div></section>")
    mand = ('<section class="gsa-hub-section" id="gsa-mandates"><div class="gsa-hub-wrap"><h2>Europe mandates by product</h2><div class="gsa-hub-grid">'
            + "".join(f'<article class="gsa-hub-card"><h3>{a(t, h)}</h3><p>{escape(d)}</p></article>' for t, d, h in MANDATES)
            + f'</div><details class="gsa-hub-all"><summary>Browse all {total} Europe pages</summary>'
            + "".join(f'<h3>{escape(n)}</h3><ul class="gsa-network-links">' + "".join(f"<li>{a(l, h)}</li>" for l, h in rows) + "</ul>" for n, rows in dirs)
            + "</details></div></section>")
    steps = ('<section class="gsa-hub-section gsa-hub-alt" id="gsa-how"><div class="gsa-hub-wrap"><h2>How a Europe mandate works</h2><ol class="gsa-hub-steps">'
             + "".join(f"<li><strong>{escape(t)}</strong><span>{escape(d)}</span></li>" for t, d in STEPS) + "</ol></div></section>")
    guides = ('<section class="gsa-hub-section" id="gsa-guides"><div class="gsa-hub-wrap"><h2>Europe guides and market insight</h2><ul class="gsa-hub-chips">'
              + "".join(f"<li>{a(l, h)}</li>" for l, h in GUIDES) + "</ul></div></section>")
    faq = ('<section class="gsa-hub-section gsa-hub-alt" id="gsa-faq"><div class="gsa-hub-wrap gsa-hub-faq"><h2>Europe GSA questions, answered</h2>'
           + "".join(f"<details><summary>{escape(q)}</summary><p>{escape(ans)}</p></details>" for q, ans in FAQ) + "</div></section>")
    cta = ('<section class="gsa-hub-cta-band" id="gsa-start"><div class="gsa-hub-wrap"><div><h2>Turn European product into Indian bookings.</h2>'
           "<p>Tell us what you sell, which markets you want and when you plan to launch.</p></div>"
           '<a class="gsa-hub-btn" href="/gsa/india/europe-dmc-representation/">Start with Europe DMC</a></div></section>')
    return f'<main id="main" class="gsa-hub">{crumbs}{hero}{what}{countries}{mand}{steps}{guides}{faq}{cta}</main>'


def seo_block():
    t, d = escape(TITLE), escape(DESC)
    img, w, h, alt = IMG
    return "\n".join([
        f'<meta name="description" content="{d}">',
        f'<meta name="keywords" content="{escape(KEYWORDS)}">',
        '<meta name="robots" content="index,follow,max-image-preview:large">',
        '<meta name="author" content="Koonafa Global">',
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
    org = {"@type": "Organization", "@id": BASE + "/global#organization", "name": "Koonafa Global", "url": BASE + "/global", "email": "Hello@koonafa.com"}
    return {"@context": "https://schema.org", "@graph": [
        {"@type": "BreadcrumbList", "@id": URL + "#gsa-breadcrumbs", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Koonafa Global", "item": BASE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Global GSA Network", "item": BASE + "/gsa/"},
            {"@type": "ListItem", "position": 3, "name": "Europe", "item": URL}]},
        {"@type": "CollectionPage", "@id": URL + "#webpage", "url": URL, "name": TITLE, "description": DESC, "inLanguage": "en",
         "breadcrumb": {"@id": URL + "#gsa-breadcrumbs"},
         "isPartOf": {"@type": "WebSite", "name": "Koonafa Global", "url": BASE + "/"},
         "mainEntity": {"@type": "ItemList", "name": "Europe country desks", "itemListElement": [
             {"@type": "ListItem", "position": i, "name": n + " representation", "url": BASE + h}
             for i, (n, h, _, _) in enumerate(COUNTRIES, 1)]}},
        {"@type": "Service", "@id": URL + "#service", "name": "GSA representation for European travel suppliers",
         "serviceType": "General sales agent representation for DMCs, hotels, attractions and tourism boards",
         "provider": {"@id": org["@id"]}, "areaServed": {"@type": "Continent", "name": "Europe"}},
        org,
        {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": ans}} for q, ans in FAQ]},
    ]}


def main():
    html = SHELL.read_text(encoding="utf-8")
    head_end = html.index("</head>")
    head, rest = html[:head_end], html[head_end:]
    head = re.sub(r"<title>.*?</title>\s*", "", head, flags=re.S)
    head = re.sub(r'<meta\s+name="(?:description|keywords|robots|author|geo\.region|geo\.placename)"[^>]*>\s*', "", head)
    head = re.sub(r'<meta\s+property="(?:og|article):[^"]*"[^>]*>\s*', "", head)
    head = re.sub(r'<meta\s+name="twitter:[^"]*"[^>]*>\s*', "", head)
    head = re.sub(r'<link rel="alternate" hreflang="[^"]*"[^>]*>\s*', "", head)
    head = re.sub(r'<link rel="canonical"[^>]*>', f'<link rel="canonical" href="{URL}">', head)
    vp = re.search(r'<meta name="viewport"[^>]*>\s*', head)
    head = head[: vp.end()] + f"<title>{escape(TITLE)}</title>\n" + seo_block() + "\n" + head[vp.end():]
    head = re.sub(r'<script type="application/ld\+json">.*?</script>',
                  lambda m: '<script type="application/ld+json">' + json.dumps(jsonld(), ensure_ascii=False) + "</script>",
                  head, count=1, flags=re.S)
    out = head + rest
    new_main = build_main()
    out = re.sub(r"<main id=\"main\".*?</main>", lambda m: new_main, out, count=1, flags=re.S)
    # header menu: add Europe to the markets list
    if 'href="/gsa/europe/"' not in out:
        out = out.replace('<li><a href="/gsa/india/">India</a></li>', '<li><a href="/gsa/india/">India</a></li><li><a href="/gsa/europe/">Europe</a></li>', 1)
    FILE.parent.mkdir(parents=True, exist_ok=True)
    FILE.write_text(out, encoding="utf-8")
    print("built gsa/europe/index.html")


if __name__ == "__main__":
    main()
