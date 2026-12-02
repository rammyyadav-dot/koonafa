"""Build the Koonafa "Reports & Resources" intelligence hub.

Run from anywhere:  python3 scripts/build_reports_resources.py

Outputs
  reports-and-resources/index.html                      hub (filterable grid)
  reports-and-resources/<cluster>/index.html            6 cluster hubs
  reports-and-resources/<cluster>/<slug>/index.html     100 report/insight pages
  reports-and-resources/reports.css, reports.js         scoped design system + filter script
  config/reports-resources-topics.json                  topic source of truth (used by tests)
  sitemap-reports-resources.xml                         dedicated sitemap
  docs/REPORTS_RESOURCES_100_SEO_PAGES.md               keyword / title table

Editorial rule: pages never republish numeric statistics. Search volumes in the
config are user-supplied directional estimates and are NOT shown on public pages.
"""
from __future__ import annotations

import json
import re
import sys
from html import escape
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from reports_content.c1_tourism import CLUSTER as C1  # noqa: E402
from reports_content.c2_hotels import CLUSTER as C2  # noqa: E402
from reports_content.c3_business import CLUSTER as C3  # noqa: E402
from reports_content.c4_sustainability import CLUSTER as C4  # noqa: E402
from reports_content.c5_culinary import CLUSTER as C5  # noqa: E402
from reports_content.c6_mice import CLUSTER as C6  # noqa: E402

HOST = "https://www.koonafa.com"
BASE = "/reports-and-resources/"
TODAY = "2026-12-02"
TODAY_LABEL = "02 Dec 2026"
OUT = ROOT / "reports-and-resources"
CLUSTERS = [C1, C2, C3, C4, C5, C6]
FOOTER = (ROOT / "components/global-footer.template").read_text().strip()

# Cluster-level editorial context (kept short; each page adds its own summary, takeaways and FAQs).
CONTEXT = {
    "tourism-performance": ("Visitor and source-market data only becomes commercially useful when it is tied to a decision: which markets to visit, which months to contract and which partners to prioritise.",
                            ["Open the latest official DET release and note its period and edition.", "Segment the figures by source market and season, not only by headline total.", "Match the strongest segments to your product and brief your trade partners."]),
    "hotel-performance": ("Hotel metrics describe results, not causes. The value lies in comparing occupancy, rate and revenue per room against a defined competitive set and then adjusting distribution.",
                          ["Define a like-for-like competitive set and period.", "Read occupancy, ADR and RevPAR together, never in isolation.", "Adjust trade contracting, packages and channel mix accordingly."]),
    "business-confidence": ("Confidence and outlook publications describe sentiment and expectations, which is context for planning rather than a forecast of any single company's performance.",
                            ["Confirm the latest quarter and survey scope with the official source.", "Track the direction over several periods instead of one reading.", "Combine sentiment with regulatory advice before committing capital."]),
    "sustainability-guides": ("Sustainability guidance is increasingly part of how corporate and international buyers select hotels, venues and event partners, so a documented approach is a commercial asset.",
                              ["Establish a baseline for energy, water and waste.", "Choose recognised standards or certification that your buyers value.", "Communicate specific, verifiable practice rather than general claims."]),
    "culinary-culture": ("Food and cultural hospitality give trade partners concrete, bookable reasons to feature a venue. The strongest offers pair authenticity with clear service standards and training.",
                         ["Research the tradition or standard and credit its source.", "Train the front-of-house and kitchen teams before launch.", "Package the experience for trade partners with clear inclusions."]),
    "mice-trade-marketing": ("Business events, exhibitions and trade marketing convert only with early planning and relevant buyer access. Calendars and bid processes change, so confirm details with organisers.",
                             ["Verify event dates, scope and requirements with the organiser.", "Define the buyers and markets you need to meet.", "Plan pre-event outreach and rapid follow-up."]),
}

SERVICE_OVERRIDES = {
    # keyword fragment -> extra Koonafa link shown first
    "india": ("/gsa/hotel-representation-india", "Hotel representation in India"),
}


def slugify(text: str) -> str:
    s = text.lower().replace("&", " and ")
    s = re.sub(r"[^a-z0-9]+", "-", s).strip("-")
    if len(s) > 75:
        s = s[:75].rsplit("-", 1)[0]
    return s


def period_of(text: str) -> str:
    years = re.findall(r"\b(2025|2026|2027)\b", text)
    return years[0] if years else "Evergreen"


def trim_desc(text: str, limit: int = 158) -> str:
    if len(text) <= limit:
        return text
    cut = text[: limit - 1].rsplit(" ", 1)[0].rstrip(",;:")
    return cut + "…"


def jsonld(obj) -> str:
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")


def load_pages():
    pages, seen, n = [], set(), 0
    for ci, c in enumerate(CLUSTERS):
        for line in c["pages"].strip().splitlines():
            f = [x.strip() for x in line.split(" || ")]
            assert len(f) == 8, line[:70]
            kw, msv, intent, title, summary, pts, q1, q2 = f
            n += 1
            slug = slugify(kw)
            assert slug not in seen, slug
            seen.add(slug)
            faqs = []
            for qa in (q1, q2):
                q, a = qa.split(" :: ")
                faqs.append((q.strip(), a.strip()))
            assert len(title) <= 60, (len(title), title)
            pages.append(dict(
                number=n, cluster=c["id"], ci=ci, keyword=kw, msv_user_supplied=msv, intent=intent,
                title=title, summary=summary, points=[p.strip() for p in pts.split(" | ")], faqs=faqs,
                slug=slug, url=f"{HOST}{BASE}{c['id']}/{slug}/", path=f"{BASE}{c['id']}/{slug}/",
                period=period_of(kw + " " + title),
            ))
    assert n == 100, n
    return pages


# --------------------------------------------------------------------------- shared chrome
def head(title, desc, canonical, schema, extra_meta=""):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc, quote=True)}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="article"><meta property="og:site_name" content="Koonafa Global">
<meta property="og:title" content="{escape(title, quote=True)}"><meta property="og:description" content="{escape(desc, quote=True)}">
<meta property="og:url" content="{canonical}"><meta property="og:image" content="{HOST}/og-image.jpg">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{escape(title, quote=True)}">
<meta name="twitter:description" content="{escape(desc, quote=True)}"><meta name="twitter:image" content="{HOST}/og-image.jpg">
<meta name="geo.region" content="AE">{extra_meta}
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600&amp;family=Plus+Jakarta+Sans:wght@400;500;600;700&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="{BASE}reports.css">
<link rel="stylesheet" href="/global-footer.css">
<script type="application/ld+json">{schema}</script>
</head>
"""


def masthead(current=True):
    cur = ' aria-current="page"' if current else ""
    return f"""<body>
<a class="skip" href="#main">Skip to content</a>
<header class="mast"><div class="wrap mast-inner">
<a class="brand" href="/global">KOONAFA<small>Hospitality Marketing &amp; Representation</small></a>
<nav class="primary-nav" aria-label="Main navigation"><a href="/global">Global</a><a href="/india">India</a><a href="/GSA">GSA</a><a href="{BASE}"{cur}>Reports &amp; Resources</a><a href="https://www.koonafa.com/About">About</a><a class="nav-contact" href="#contact">Partner With Us</a></nav>
</div></header>
"""


def tail(script=False):
    js = f'<script src="{BASE}reports.js" defer></script>\n' if script else ""
    return f"{FOOTER}\n{js}</body>\n</html>\n"


def crumb(items):
    out = []
    for i, (label, href) in enumerate(items):
        out.append(f'<a href="{href}">{escape(label)}</a>' if href else f'<span aria-current="page">{escape(label)}</span>')
    return '<nav class="crumb" aria-label="Breadcrumb">' + "<span>/</span>".join(out) + "</nav>"


def card(p, cl):
    text = f'{p["title"]} {p["keyword"]} {p["summary"]}'.lower()
    return (f'<article class="card" data-cluster="{p["cluster"]}" data-period="{p["period"]}" data-text="{escape(text, quote=True)}">'
            f'<a class="card-art art-{p["ci"]+1}" href="{p["path"]}" aria-hidden="true" tabindex="-1"></a>'
            f'<div class="card-body"><p class="chip">{escape(cl["tag"])}</p><p class="card-date">Updated {TODAY_LABEL}</p>'
            f'<h3><a href="{p["path"]}">{escape(p["title"])}</a></h3><p class="card-sum">{escape(p["summary"])}</p></div></article>')


# --------------------------------------------------------------------------- page builders
def build_page(p, pages):
    cl = CLUSTERS[p["ci"]]
    ctx, steps = CONTEXT[cl["id"]]
    siblings = [x for x in pages if x["cluster"] == cl["id"]]
    idx = siblings.index(p)
    related = [siblings[(idx + k) % len(siblings)] for k in (1, 2, -1)]
    services = list(cl["services"])
    for frag, link in SERVICE_OVERRIDES.items():
        if frag in p["keyword"] and link not in services:
            services = [link] + services[:2]
    faqs = p["faqs"] + cl["faqs"]
    h1 = re.sub(r"\s*\|\s*Koonafa$", "", p["title"])
    desc = trim_desc(p["summary"])
    mail_consult = f"mailto:Hello@koonafa.com?subject={quote('Dubai market consultation: ' + p['keyword'])}"
    mail_outlook = f"mailto:Hello@koonafa.com?subject={quote('Request: Koonafa India-Dubai B2B Contracting & Rate Outlook')}"
    schema = jsonld({"@context": "https://schema.org", "@graph": [
        {"@type": "Article", "@id": p["url"] + "#article", "headline": h1, "description": desc, "url": p["url"],
         "mainEntityOfPage": p["url"], "datePublished": TODAY, "dateModified": TODAY, "inLanguage": "en",
         "about": {"@type": "Thing", "name": "Dubai tourism market"}, "keywords": p["keyword"], "articleSection": cl["label"],
         "author": {"@type": "Organization", "name": "Koonafa Global"},
         "publisher": {"@type": "Organization", "name": "Koonafa", "url": HOST + "/", "logo": {"@type": "ImageObject", "url": HOST + "/og-image.jpg"}},
         "isPartOf": {"@id": f"{HOST}{BASE}#collection"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": HOST + "/"},
            {"@type": "ListItem", "position": 2, "name": "Reports & Resources", "item": HOST + BASE},
            {"@type": "ListItem", "position": 3, "name": cl["label"], "item": f"{HOST}{BASE}{cl['id']}/"},
            {"@type": "ListItem", "position": 4, "name": h1, "item": p["url"]}]},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
    ]})
    box_rows = [("Topic", p["keyword"][0].upper() + p["keyword"][1:]), ("Best for", cl["audience"]), ("Primary source", cl["source"]),
                ("Refresh cadence", cl["cadence"]), ("Data status", "No unverified statistics are published on this page")]
    dl = "".join(f"<div><dt>{escape(k)}</dt><dd>{escape(v)}</dd></div>" for k, v in box_rows)
    html = head(p["title"], desc, p["url"], schema)
    html += masthead()
    html += f"""<main id="main">
<section class="hero hero-page" aria-labelledby="page-title"><div class="wrap">
{crumb([("Home", "/"), ("Reports & Resources", BASE), (cl["label"], f"{BASE}{cl['id']}/"), (h1, None)])}
<p class="eyebrow">{escape(cl["label"]).upper()} / REPORT {p["number"]:03d}</p>
<h1 id="page-title">{escape(h1)}</h1>
<p class="hero-lead">{escape(p["summary"])}</p>
<p class="meta"><span class="chip chip-light">{escape(cl["tag"])}</span> Updated {TODAY_LABEL} · Independent analysis by Koonafa</p>
</div></section>
<section class="section"><div class="wrap article-grid">
<article class="prose">
<aside class="keybox" aria-labelledby="kb-title"><h2 id="kb-title">Key takeaways &amp; executive data box</h2>
<ul class="ticks">{"".join(f"<li>{escape(x)}</li>" for x in p["points"])}</ul>
<dl>{dl}</dl></aside>
<h2>Why this matters to {escape(cl["audience"][0].lower() + cl["audience"][1:])}</h2>
<p>{escape(ctx)}</p>
<h2>How to use this insight</h2>
<ol class="steps">{"".join(f"<li>{escape(s)}</li>" for s in steps)}</ol>
<h2>Source and data transparency</h2>
<p>Koonafa is an independent hospitality marketing and representation agency. It is not part of, endorsed by or speaking for the Dubai Department of Economy and Tourism (DET). Figures, definitions and requirements change, so this page deliberately avoids quoting unverified numbers: open the latest <a href="https://www.dubaidet.gov.ae/" rel="noopener" target="_blank">official DET publication</a>, note its edition and period, then apply the reading guide above.</p>
<h2>Frequently asked questions</h2>
<div class="faq">{"".join(f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>" for q, a in faqs)}</div>
</article>
<aside class="side" aria-label="Related links">
<h2>Koonafa services</h2><ul class="linklist">{"".join(f'<li><a href="{h}">{escape(t)}</a></li>' for h, t in services)}</ul>
<h2>Related reports</h2><ul class="linklist">{"".join(f'<li><a href="{r["path"]}">{escape(r["title"])}</a></li>' for r in related)}</ul>
<h2>Explore</h2><ul class="linklist"><li><a href="{BASE}{cl['id']}/">All {escape(cl["label"])}</a></li><li><a href="{BASE}">Reports &amp; Resources hub</a></li></ul>
</aside></div></section>
<section class="cta" id="contact"><div class="wrap cta-inner"><div><p class="eyebrow">TURN INSIGHT INTO CONTRACTING POWER</p><h2>Talk to Koonafa about your Dubai market plan</h2><p>Share your product, source markets and timeline. We will reply with how representation, trade engagement and market intelligence can support it.</p></div>
<div class="cta-actions"><a class="btn btn-gold" href="{mail_consult}">Book a 15-minute consultation</a><a class="btn btn-light" href="{mail_outlook}">Request the India–Dubai rate outlook</a></div></div></section>
</main>
"""
    html += tail()
    return html


def build_cluster(c, pages):
    cps = [p for p in pages if p["cluster"] == c["id"]]
    url = f"{HOST}{BASE}{c['id']}/"
    title = f"{c['label']} | Dubai Reports & Resources"
    if len(title) > 60:
        title = f"{c['label']} | Koonafa Insights"
    desc = trim_desc(f"{c['blurb']} {len(cps)} reading guides from Koonafa.")
    schema = jsonld({"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": url + "#page", "url": url, "name": c["label"], "description": desc,
         "isPartOf": {"@id": f"{HOST}{BASE}#collection"}, "publisher": {"@type": "Organization", "name": "Koonafa", "url": HOST + "/"}},
        {"@type": "ItemList", "itemListElement": [{"@type": "ListItem", "position": i + 1, "url": p["url"], "name": p["title"]} for i, p in enumerate(cps)]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": HOST + "/"},
            {"@type": "ListItem", "position": 2, "name": "Reports & Resources", "item": HOST + BASE},
            {"@type": "ListItem", "position": 3, "name": c["label"], "item": url}]}]})
    html = head(title, desc, url, schema).replace('og:type" content="article"', 'og:type" content="website"')
    html += masthead()
    html += f"""<main id="main">
<section class="hero hero-page" aria-labelledby="page-title"><div class="wrap">
{crumb([("Home", "/"), ("Reports & Resources", BASE), (c["label"], None)])}
<p class="eyebrow">REPORTS &amp; RESOURCES / {len(cps)} GUIDES</p>
<h1 id="page-title">{escape(c["label"])}</h1>
<p class="hero-lead">{escape(c["blurb"])}</p>
<p class="meta">Best for: {escape(c["audience"])}. Primary source: {escape(c["source"])}.</p>
</div></section>
<section class="section"><div class="wrap"><div class="grid">{"".join(card(p, c) for p in cps)}</div>
<p class="note">Independent commentary by Koonafa; not affiliated with DET. Always confirm figures and requirements with the official source.</p></div></section>
<section class="cta" id="contact"><div class="wrap cta-inner"><div><p class="eyebrow">WORK WITH KOONAFA</p><h2>Put this intelligence to work</h2><p>Representation, trade engagement and marketing for hotels, DMCs and venues.</p></div>
<div class="cta-actions"><a class="btn btn-gold" href="mailto:Hello@koonafa.com?subject={quote('Dubai market consultation: ' + c['label'])}">Book a 15-minute consultation</a><a class="btn btn-light" href="{BASE}">All reports</a></div></div></section>
</main>
"""
    return html + tail()


def build_hub(pages):
    url = HOST + BASE
    title = "Reports & Resources: Dubai Hospitality Market Insights"
    desc = "Independent guides to Dubai tourism, hotel performance, business confidence and trade events, with reading notes on official DET reports."
    schema = jsonld({"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage", "@id": url + "#collection", "url": url, "name": title, "description": desc, "inLanguage": "en",
         "about": {"@type": "Thing", "name": "Dubai tourism market"}, "publisher": {"@type": "Organization", "name": "Koonafa", "url": HOST + "/"}},
        {"@type": "ItemList", "numberOfItems": len(pages), "itemListElement": [{"@type": "ListItem", "position": p["number"], "url": p["url"], "name": p["title"]} for p in pages]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Home", "item": HOST + "/"},
            {"@type": "ListItem", "position": 2, "name": "Reports & Resources", "item": url}]}]})
    html = head(title, desc, url, schema).replace('og:type" content="article"', 'og:type" content="website"')
    html += masthead()
    topics = "".join(f'<option value="{c["id"]}">{escape(c["label"])}</option>' for c in CLUSTERS)
    periods = "".join(f'<option value="{x}">{x}</option>' for x in ("2026", "2025", "2027", "Evergreen"))
    cards = "".join(card(p, CLUSTERS[p["ci"]]) for p in pages)
    hubs = "".join(f'<a class="hubcard" href="{BASE}{c["id"]}/"><strong>{escape(c["label"])}</strong><span>{escape(c["blurb"])}</span></a>' for c in CLUSTERS)
    html += f"""<main id="main">
<section class="hero hero-page" aria-labelledby="page-title"><div class="wrap">
{crumb([("Home", "/"), ("Reports & Resources", None)])}
<p class="eyebrow">KOONAFA / DUBAI MARKET INTELLIGENCE</p>
<h1 id="page-title">The latest research and insights</h1>
<p class="hero-lead">Explore reading guides to official industry reports, research, data and trends across Dubai's market, and practical hospitality guides, curated by Koonafa for hotels, DMCs, airlines and event teams.</p>
<p class="meta">Data-driven hospitality growth: decoding official Dubai market intelligence for global travel leaders. Independent commentary; not affiliated with DET.</p>
</div></section>
<section class="section" aria-labelledby="browse-title"><div class="wrap">
<h2 id="browse-title" class="sr-only">Browse all reports</h2>
<form class="filters" id="filters" role="search" onsubmit="return false">
<label>Topic<select id="f-topic"><option value="">All topics</option>{topics}</select></label>
<label>Reporting period<select id="f-period"><option value="">All periods</option>{periods}</select></label>
<label class="grow">Search<input id="f-q" type="search" placeholder="Search reports, e.g. occupancy, India, MICE" autocomplete="off"></label>
<button type="button" class="clear" id="f-clear">Clear all</button>
</form>
<div class="grid" id="grid">{cards}</div>
<p class="count" id="count" role="status" aria-live="polite">You've viewed {min(12, len(pages))} of {len(pages)} items</p>
<p class="more"><button type="button" class="btn btn-soft" id="more">Show more ›</button></p>
<noscript><p class="note">JavaScript is off, so all {len(pages)} items are listed above.</p></noscript>
</div></section>
<section class="section cream" aria-labelledby="topics-title"><div class="wrap"><p class="eyebrow">SIX TOPIC LIBRARIES</p><h2 id="topics-title" class="heading">Browse by topic</h2><div class="hubgrid">{hubs}</div></div></section>
<section class="cta" id="contact"><div class="wrap cta-inner"><div><p class="eyebrow">STAY UPDATED</p><h2>Official data. Commercial context.</h2><p>Request Koonafa's India–Dubai B2B contracting and rate outlook, or book a short market-entry consultation. Official numbers always come from DET; Koonafa adds trade-side interpretation and representation.</p></div>
<div class="cta-actions"><a class="btn btn-gold" href="mailto:Hello@koonafa.com?subject={quote('Dubai market consultation')}">Book a 15-minute consultation</a><a class="btn btn-light" href="mailto:Hello@koonafa.com?subject={quote('Request: Koonafa India-Dubai B2B Contracting & Rate Outlook')}">Request the rate outlook</a></div></div></section>
</main>
"""
    return html + tail(script=True)


CSS = """/* Koonafa Reports & Resources: scoped Royal Brown / Sandstone system (matches Dubai service pages). */
:root{--brown:#5B3A1E;--sand:#D4A373;--cream:#FAF8F4;--ivory:#F5F1EB;--ink:#1A1A1A;--muted:#5f5a54;--line:#E7DFD5;--serif:'Cormorant Garamond',Georgia,serif;--sans:'Plus Jakarta Sans',Arial,sans-serif}
*,*::before,*::after{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:96px}
body{margin:0;background:#fff;color:var(--ink);font:400 15px/1.8 var(--sans);-webkit-font-smoothing:antialiased}
a{color:inherit;text-decoration:none}a:hover{text-decoration:underline;text-underline-offset:4px}a:focus-visible,button:focus-visible,select:focus-visible,input:focus-visible,summary:focus-visible{outline:2px solid var(--brown);outline-offset:3px}
.wrap{width:min(100% - 72px,1240px);margin:auto}.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
.skip{position:absolute;top:-90px;left:16px;background:#fff;color:var(--brown);padding:10px;z-index:90}.skip:focus{top:10px}
.mast{background:#fff;border-bottom:1px solid var(--line);position:sticky;top:0;z-index:50}.mast-inner{min-height:84px;display:flex;gap:28px;justify-content:space-between;align-items:center}
.brand{font:500 30px/1.1 var(--serif);letter-spacing:.19em;color:var(--brown);white-space:nowrap}.brand small{display:block;font:600 9px/1.7 var(--sans);letter-spacing:.14em;color:var(--muted);text-transform:uppercase;margin-top:3px}
.primary-nav{display:flex;align-items:center;gap:22px;flex-wrap:wrap;justify-content:flex-end}.primary-nav a{font:700 10px/1.5 var(--sans);letter-spacing:.14em;text-transform:uppercase;min-height:36px;display:inline-flex;align-items:center;border-bottom:2px solid transparent}
.primary-nav a[aria-current="page"]{border-bottom-color:var(--brown);color:var(--brown)}.primary-nav .nav-contact{border:1px solid var(--brown);padding:8px 16px;color:var(--brown)}
.hero{background:linear-gradient(120deg,#2a1c10 0%,#4a2f19 55%,#5B3A1E 100%);color:#fff}.hero-page{padding:56px 0 70px}
.crumb{font-size:12px;color:#EDDAC6;display:flex;gap:8px;flex-wrap:wrap;margin-bottom:34px}.crumb a{text-decoration:underline;text-underline-offset:4px}
.eyebrow{font-size:10px;font-weight:700;letter-spacing:.23em;text-transform:uppercase;color:var(--sand);margin:0 0 10px}
.hero h1{font:400 clamp(40px,5.4vw,76px)/1.06 var(--serif);letter-spacing:-.02em;margin:0 0 20px;max-width:960px;text-wrap:balance}
.hero-lead{font-size:16px;max-width:780px;color:#F2E6D8;margin:0 0 18px}.meta{font-size:12px;color:#EDDAC6;margin:0}
.chip{display:inline-block;border:1px solid var(--line);color:var(--brown);font:700 9px/1 var(--sans);letter-spacing:.12em;text-transform:uppercase;padding:6px 8px;margin:0 0 8px}.chip-light{border-color:#EDDAC6;color:#EDDAC6;margin:0 6px 0 0}
.section{padding:clamp(48px,6vw,88px) 0}.cream{background:var(--cream)}.heading{font:400 clamp(36px,4vw,56px)/1.1 var(--serif);margin:8px 0 28px}
.filters{display:flex;gap:14px;align-items:flex-end;flex-wrap:wrap;margin-bottom:28px}.filters label{display:flex;flex-direction:column;gap:6px;font:700 10px/1 var(--sans);letter-spacing:.14em;text-transform:uppercase;color:var(--muted)}
.filters select,.filters input{min-height:46px;border:1px solid #cfc4b6;background:#fff;padding:0 12px;font:500 14px var(--sans);color:var(--ink);min-width:220px}.filters .grow{flex:1;min-width:240px}.filters .grow input{width:100%}
.clear{margin-left:auto;background:none;border:0;color:var(--brown);font:700 12px var(--sans);text-decoration:underline;text-underline-offset:4px;cursor:pointer;min-height:44px}
.grid{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:22px}.card{border:1px solid var(--line);background:#fff;display:flex;flex-direction:column}.card[hidden]{display:none}
.card-art{display:block;min-height:96px}
.art-1{background:linear-gradient(135deg,#1f4d4a,#2f7a73)}.art-2{background:linear-gradient(135deg,#5B3A1E,#9a6a3c)}.art-3{background:linear-gradient(135deg,#27405c,#4d739c)}.art-4{background:linear-gradient(135deg,#2d5a3a,#5e9a6c)}.art-5{background:linear-gradient(135deg,#7a3b2a,#bb6a4c)}.art-6{background:linear-gradient(135deg,#3a3a3a,#6a6a6a)}
.card-body{padding:18px;display:flex;flex-direction:column;flex:1}.card-date{font-size:11px;color:var(--muted);margin:0 0 8px}.card h3{font:500 22px/1.2 var(--serif);margin:0 0 10px}.card-sum{font-size:13px;color:var(--muted);margin:0}
.count{text-align:center;color:var(--muted);margin:34px 0 14px}.more{text-align:center;margin:0}.note{font-size:12px;color:var(--muted);margin-top:26px}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:48px;padding:0 24px;font:700 11px/1 var(--sans);letter-spacing:.13em;text-transform:uppercase;border:1px solid transparent;cursor:pointer}.btn:hover{text-decoration:none}
.btn-gold{background:var(--sand);color:#2a1c10}.btn-light{border-color:#fff;color:#fff}.btn-soft{background:#e6f4f2;color:var(--brown)}
.hubgrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:1px;background:var(--line);border:1px solid var(--line)}.hubcard{background:#fff;padding:26px;display:flex;flex-direction:column;gap:10px}.hubcard strong{font:500 26px/1.2 var(--serif);color:var(--brown)}.hubcard span{font-size:13px;color:var(--muted)}
.article-grid{display:grid;grid-template-columns:minmax(0,1fr) 320px;gap:clamp(30px,5vw,72px);align-items:start}.prose h2{font:400 clamp(30px,3vw,40px)/1.15 var(--serif);margin:42px 0 14px;color:var(--brown)}.prose p,.prose li{font-size:15px;color:#3b3731}.prose a{text-decoration:underline;text-underline-offset:4px;color:var(--brown)}
.keybox{background:var(--cream);border:1px solid var(--line);border-left:4px solid var(--brown);padding:24px 26px}.keybox h2{margin:0 0 12px;font-size:28px}.ticks{padding-left:20px;margin:0 0 16px}.keybox dl{margin:0;display:grid;gap:8px}.keybox dl div{display:grid;grid-template-columns:130px 1fr;gap:12px;border-top:1px solid var(--line);padding-top:8px}.keybox dt{font:700 10px/1.8 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:var(--muted)}.keybox dd{margin:0;font-size:14px}
.steps{padding-left:22px}.side{position:sticky;top:104px;border:1px solid var(--line);padding:22px;background:#fff}.side h2{font:500 22px/1.2 var(--serif);margin:0 0 10px;color:var(--brown)}.linklist{list-style:none;padding:0;margin:0 0 22px}.linklist li{border-top:1px solid var(--line)}.linklist a{display:block;padding:10px 0;font-size:13px}
.faq details{padding:16px 0;border-bottom:1px solid var(--line)}.faq summary{cursor:pointer;font:500 22px/1.3 var(--serif)}.faq p{margin:10px 0 0}
.cta{background:var(--brown);color:#fff;padding:64px 0}.cta-inner{display:flex;align-items:center;justify-content:space-between;gap:34px}.cta h2{font:400 clamp(34px,4vw,54px)/1.1 var(--serif);margin:8px 0 12px}.cta p{color:#EDDCCC;max-width:720px;margin:0}.cta-actions{display:flex;flex-direction:column;gap:12px;flex-shrink:0}
@media(max-width:1100px){.grid{grid-template-columns:repeat(3,minmax(0,1fr))}.primary-nav{gap:14px}}
@media(max-width:900px){.grid{grid-template-columns:repeat(2,minmax(0,1fr))}.hubgrid{grid-template-columns:1fr}.article-grid{grid-template-columns:1fr}.side{position:static}.mast-inner{flex-direction:column;align-items:flex-start;padding-block:16px;gap:12px}.primary-nav{justify-content:flex-start}.cta-inner{flex-direction:column;align-items:flex-start}}
@media(max-width:600px){.wrap{width:min(100% - 36px,1240px)}.grid{grid-template-columns:1fr}.keybox dl div{grid-template-columns:1fr;gap:2px}.filters select,.filters input{min-width:0;width:100%}.filters label{width:100%}.clear{margin-left:0}.cta-actions{width:100%}.cta-actions .btn{width:100%}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}}
"""

JS = """/* Reports & Resources hub: progressive enhancement (all items render without JavaScript). */
(function () {
  var grid = document.getElementById('grid');
  if (!grid) return;
  var cards = Array.prototype.slice.call(grid.querySelectorAll('.card'));
  var topic = document.getElementById('f-topic'), period = document.getElementById('f-period');
  var q = document.getElementById('f-q'), count = document.getElementById('count');
  var more = document.getElementById('more'), clear = document.getElementById('f-clear');
  var STEP = 12, shown = STEP;

  function matches() {
    var t = topic.value, p = period.value, s = q.value.trim().toLowerCase();
    return cards.filter(function (c) {
      return (!t || c.dataset.cluster === t) && (!p || c.dataset.period === p) && (!s || c.dataset.text.indexOf(s) > -1);
    });
  }
  function render() {
    var list = matches();
    cards.forEach(function (c) { c.hidden = true; });
    list.slice(0, shown).forEach(function (c) { c.hidden = false; });
    var n = Math.min(shown, list.length);
    count.textContent = list.length ? "You've viewed " + n + ' of ' + list.length + ' items' : 'No reports match these filters.';
    more.hidden = n >= list.length;
  }
  function reset() { shown = STEP; render(); }
  [topic, period].forEach(function (el) { el.addEventListener('change', reset); });
  q.addEventListener('input', reset);
  more.addEventListener('click', function () { shown += STEP; render(); });
  clear.addEventListener('click', function () { topic.value = ''; period.value = ''; q.value = ''; reset(); });
  var preset = new URLSearchParams(location.search).get('topic');
  if (preset) topic.value = preset;
  render();
})();
"""


def main():
    pages = load_pages()
    OUT.mkdir(exist_ok=True)
    (OUT / "reports.css").write_text(CSS)
    (OUT / "reports.js").write_text(JS)
    (OUT / "index.html").write_text(build_hub(pages))
    for c in CLUSTERS:
        d = OUT / c["id"]
        d.mkdir(exist_ok=True)
        (d / "index.html").write_text(build_cluster(c, pages))
    descs, titles = set(), set()
    for p in pages:
        d = OUT / p["cluster"] / p["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(build_page(p, pages))
        assert trim_desc(p["summary"]) not in descs, p["slug"]
        assert p["title"] not in titles, p["title"]
        descs.add(trim_desc(p["summary"]))
        titles.add(p["title"])

    # topic config (source of truth for tests/docs)
    cfg = {"schema_version": 1, "market": "Dubai, United Arab Emirates",
           "note": "Search volumes (msv_user_supplied) are directional estimates supplied by the client and have NOT been verified in Google Keyword Planner. They are never shown on public pages. Pages must not quote unverified statistics or imply DET affiliation.",
           "clusters": [{"id": c["id"], "label": c["label"], "tag": c["tag"], "audience": c["audience"]} for c in CLUSTERS],
           "pages": [{k: p[k] for k in ("number", "cluster", "keyword", "msv_user_supplied", "intent", "title", "slug", "path", "period")} for p in pages]}
    (ROOT / "config/reports-resources-topics.json").write_text(json.dumps(cfg, indent=2, ensure_ascii=False) + "\n")

    # sitemap
    urls = [(HOST + BASE, "weekly", "0.8")] + [(f"{HOST}{BASE}{c['id']}/", "weekly", "0.7") for c in CLUSTERS] + [(p["url"], "monthly", "0.6") for p in pages]
    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    sm += [f"  <url><loc>{u}</loc><lastmod>{TODAY}</lastmod><changefreq>{f}</changefreq><priority>{pr}</priority></url>" for u, f, pr in urls]
    sm.append("</urlset>")
    (ROOT / "sitemap-reports-resources.xml").write_text("\n".join(sm) + "\n")

    # docs
    md = ["# Koonafa Reports & Resources: 100 SEO / AEO pages", "",
          "Hub: `/reports-and-resources/` · 6 topic libraries · 100 reading-guide pages. Rebuild with `python3 scripts/build_reports_resources.py`.", "",
          "**Editorial rules**", "- Search volumes below are client-supplied directional estimates, **not verified in Google Keyword Planner**; never publish them.",
          "- Pages contain no numeric statistics; they teach readers how to use official DET publications and cite the edition.",
          "- Koonafa is not affiliated with DET. No claims of official, Michelin, government or event-organiser status.",
          "- Copy is a structured first draft: add original case studies, verified data and named sources before relying on it for rankings.", ""]
    for c in CLUSTERS:
        md += [f"## {c['label']}", "", "| # | Keyword | Est. MSV (unverified) | Intent | Title | URL |", "|---|---|---|---|---|---|"]
        for p in pages:
            if p["cluster"] == c["id"]:
                md.append(f"| {p['number']} | {p['keyword']} | {p['msv_user_supplied']} | {p['intent']} | {p['title']} | `{p['path']}` |")
        md.append("")
    (ROOT / "docs/REPORTS_RESOURCES_100_SEO_PAGES.md").write_text("\n".join(md))
    print(f"Built hub, {len(CLUSTERS)} topic hubs and {len(pages)} pages.")


if __name__ == "__main__":
    main()
