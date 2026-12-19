"""Build the Hotel Distribution section, and its sitemap."""
import json
from collections import defaultdict
from html import escape
from pathlib import Path
from urllib.parse import quote
from xml.sax.saxutils import escape as xml_escape

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://www.koonafa.com"
HUB = "/global/hotel-distribution/"
SITE = ROOT / HUB.strip("/")
ROWS = json.loads((ROOT / "config/hotel-distribution.json").read_text())
EDITORIAL = json.loads((ROOT / "config/hotel-distribution-editorial.json").read_text())
FOOTER = (ROOT / "components/global-footer.template").read_text()
REVIEW_NOTES = {}
for line in (ROOT / "config/hotel-distribution-review-notes.tsv").read_text().splitlines():
    topic_id, evidence, decision = line.split("\t")
    assert int(topic_id) not in REVIEW_NOTES
    REVIEW_NOTES[int(topic_id)] = (evidence, decision)
assert set(REVIEW_NOTES) == {row["id"] for row in ROWS}

GROUPS = {
    "services": ("OTA & distribution services", "hotel"),
    "technology": ("Channel management technology", "technology"),
    "sales-channels": ("OTA, GDS & trade channels", "trade"),
    "platforms": ("Platform evaluation guides", "portfolio"),
    "guides": ("Hotel distribution guides", "guide"),
}
FORMATS = {
    "S": ("Transactional", "Service Page"),
    "T": ("Transactional", "Demo Checklist"),
    "C": ("Commercial", "Evaluation Guide"),
    "V": ("Commercial", "Vendor Evaluation"),
    "I": ("Informational", "Editorial Guide"),
}
EXTERNAL = {
    24: ("Booking.com Connectivity APIs", "https://developers.booking.com/connectivity/docs"),
    119: ("Expedia Group lodging connectivity", "https://developers.expediagroup.com/supply/lodging"),
    348: ("Google Hotel Center price accuracy", "https://support.google.com/hotelprices/answer/6064419"),
    39: ("AxisRooms channel manager", "https://www.axisrooms.com/lp/channel-manager/"),
    27: ("STAAH product documentation", "https://www.staah.com/"),
    198: ("STAAH product documentation", "https://www.staah.com/"),
    7: ("SiteMinder channel manager", "https://www.siteminder.com/hotel-channel-manager/"),
    16: ("Cloudbeds channel manager", "https://www.cloudbeds.com/channel-manager/"),
}
REGIONAL = [
    ("India OTA management", "/india/revenue-distribution/ota-management/"),
    ("India channel management", "/india/revenue-distribution/channel-management/"),
    ("Hotel revenue management in India", "/india/revenue-distribution/"),
    ("Hotel revenue management in UAE", "/global/UAE/hotel-revenue-management/"),
    ("UAE hotel OTA management", "/global/UAE/hotel-ota-management/"),
    ("Abu Dhabi hotel OTA management", "/global/UAE/abu-dhabi/hotel-ota-management/"),
]
SHARED = {
    "S": ("What to share for a review", "Bring one property or a representative portfolio sample, its largest source markets and the channel reports you currently use. Redact guest details. Koonafa can discuss the distribution scope and where to start."),
    "T": ("What to record before signing", "Capture the product edition, supported integrations, results from each test and the response time promised for a failed update. Use the same checklist across demos so the comparison reflects the same property workflow."),
    "C": ("How to make the decision", "Write down the current workflow and required outcome before speaking with a provider. Compare the result against the same property dates and rate conditions, then record the cost, manual work and the person responsible for support."),
    "V": ("Questions to include in the vendor brief", "Request the current supported connection list, implementation scope and escalation path in writing. Ask which functions depend on the property system, channel, market or contract tier. This independent buyer guide describes evaluation steps."),
    "I": ("Apply it to your property", "Use a single property, a future test date and one rate plan to map the process. Record the system of record, who can update it and how the team checks the guest-facing result. Add a named owner for discrepancies."),
}

def route(row):
    return f'{HUB}{row["section"]}/{row["slug"]}/'

def link(label, url):
    return f'<a href="{escape(url, quote=True)}">{escape(label)}</a>'

def items(links):
    return "".join(f"<li>{link(label, url)}</li>" for label, url in links)

def page(title, h1, tagline, description, path, group, body, cta, interactive=False, seo_title=None, extra_graph=(), inquiry=None):
    image = f"{HUB}media/{GROUPS[group][1]}"
    canonical = BASE + path
    group_name = GROUPS[group][0]
    breadcrumb = [("Home", "/"), ("Global Hospitality", "/global"), ("Hotel Distribution", HUB)]
    if path != HUB:
        breadcrumb.append((group_name, f"{HUB}#{group}"))
        breadcrumb.append((h1, path))
    structured = {
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "WebPage", "@id": canonical + "#webpage", "url": canonical, "name": h1,
             "description": description, "inLanguage": "en",
             "breadcrumb": {"@id": canonical + "#breadcrumbs"}},
            {"@type": "BreadcrumbList", "@id": canonical + "#breadcrumbs",
             "itemListElement": [
                 {"@type": "ListItem", "position": i, "name": name, "item": BASE + url}
                 for i, (name, url) in enumerate(breadcrumb, 1)
             ]},
        ],
    }
    structured["@graph"].extend(extra_graph)
    trails = items(breadcrumb[:-1]) + f'<li aria-current="page">{escape(breadcrumb[-1][0])}</li>'
    h1 = escape(h1)
    description = escape(description, quote=True)
    submit_text = "Hello Koonafa Global, I would like to discuss " + title + "."
    whatsapp = f"https://wa.me/919172712982?text={quote(submit_text)}"
    mail = f"mailto:Hello@koonafa.com?subject={quote(title)}"
    inq_title, inq_copy = inquiry or ("Discuss your distribution brief", "Share your property type, target markets and the booking channels you want to review.")
    conversion_script = f'<script defer src="{HUB}conversion.js"></script>\n' if interactive else ""
    # The photographs are editorial illustrations for hotel distribution, so the hero is decorative.
    return f"""<!doctype html>
<!-- Generated by scripts/build_hotel_distribution.py -->
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(seo_title or title + " | Koonafa")}</title>
  <meta name="description" content="{description}">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Koonafa Global">
  <meta property="og:title" content="{escape(seo_title or title + " | Koonafa", quote=True)}">
  <meta property="og:description" content="{description}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{BASE}{image}-900.webp">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="/favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{HUB}distribution.css">
  <link rel="stylesheet" href="/global-footer.css">
{conversion_script}  <script type="application/ld+json">{json.dumps(structured).replace("<", chr(92) + "u003c")}</script>
</head>
<body>
  <a class="skip" href="#main">Skip to content</a>
  <header class="mast">
    <div class="wrap">
      <a class="wordmark" href="/global">KOONAFA</a>
      <nav aria-label="Primary">
        <a href="/global">Global</a>
        <a href="{HUB}#service-menu">Revenue &amp; Distribution</a>
        <a href="/reports-and-resources/">Resources</a>
      </nav>
    </div>
  </header>
  <nav class="breadcrumbs" aria-label="Breadcrumb"><ol class="wrap">{trails}</ol></nav>
  <main id="main">
    <section class="hero" aria-labelledby="page-title">
      <div class="wrap hero-layout">
        <div><h1 id="page-title">{h1}</h1><p>{escape(tagline)}</p>
          <div class="actions">{cta}</div></div>
        <img src="{image}-900.webp" srcset="{image}-480.webp 480w, {image}-900.webp 900w"
          sizes="(max-width: 740px) calc(100vw - 40px), 550px" width="900" height="540" alt="" fetchpriority="high">
      </div>
    </section>
    {body}
    <section class="inquiry" id="contact" aria-labelledby="contact-heading">
      <div class="wrap">
        <h2 id="contact-heading">{escape(inq_title)}</h2>
        <p>{escape(inq_copy)}</p>
        <div class="actions"><a class="button dark" href="{whatsapp}">Ask Koonafa on WhatsApp</a><a class="button" href="{mail}">Email Koonafa</a></div>
      </div>
    </section>
  </main>
{FOOTER}
</body>
</html>
"""

def printable_checklist():
    rows = "".join(f"<tr><th scope='row'>{name}</th><td></td><td></td><td></td></tr>" for name in
                   ("Direct website", "Online travel agencies", "GDS and travel agencies", "Bedbanks and wholesalers", "Hotel metasearch"))
    return f"""<h2>Printable channel worksheet</h2>
<p>Print this page or save it as a PDF from the print dialog. Use one sheet per property and attach the current list of rate plans.</p>
<table class="checksheet"><thead><tr><th scope="col">Channel</th><th scope="col">Rate owner</th><th scope="col">Fees and terms</th><th scope="col">Last check</th></tr></thead>
<tbody>{rows}</tbody></table>"""

def ota_audit():
    return """<section class="conversion-panel" id="engagement-options" aria-labelledby="plan-heading">
<h2 id="plan-heading">Compare OTA management scopes</h2>
<p>Start with the scope that matches your property. Pricing and deliverables are confirmed in your proposal.</p>
<table>
  <thead><tr><th scope="col">Scope</th><th scope="col">Starting point</th></tr></thead>
  <tbody>
    <tr><th scope="row">Silver</th><td>A baseline audit of listing accuracy, rate plans and availability.</td></tr>
    <tr><th scope="row">Gold</th><td>Ongoing review of OTA listings, promotions and stayed net revenue.</td></tr>
    <tr><th scope="row">Platinum</th><td>Multi-property coordination with portfolio reporting and escalation owners.</td></tr>
  </tbody>
</table></section>
<section class="conversion-panel" id="audit" aria-labelledby="audit-heading">
<h2 id="audit-heading">Request a free initial audit</h2>
<p>Share your property name, market and priority. WhatsApp opens with your brief ready for you to send.</p>
<form id="audit-form" hidden>
  <div class="conversion-fields">
    <label>Property name <input name="property" required maxlength="100" pattern=".*\\S.*"></label>
    <label>City or market <input name="market" required maxlength="100" pattern=".*\\S.*"></label>
    <label>Priority <select name="priority">
      <option>OTA listing visibility</option><option>Rates and promotions</option>
      <option>Inventory and connectivity</option><option>Portfolio performance</option>
    </select></label>
  </div>
  <button type="submit" class="button dark">Continue to WhatsApp</button>
</form>
<p id="audit-fallback"><a href="#contact">Contact Koonafa about an initial audit</a>.</p>
</section>"""


def commission_calculator():
    return """<section class="conversion-panel" id="compare-fees" aria-labelledby="fee-heading">
<h2 id="fee-heading">Compare commission and management fees</h2>
<p>Use one month of eligible room revenue for all inputs. OTA commission is a channel cost. A retainer or revenue-share fee is the management cost you pay separately.</p>
<form id="commission-calculator" hidden>
  <div class="conversion-fields">
    <label>Currency <select name="currency"><option>INR</option><option>AED</option><option>USD</option><option>EUR</option></select></label>
    <label>Monthly room revenue <input name="revenue" type="number" inputmode="decimal" min="0" max="1000000000000" step="0.01" required></label>
    <label>OTA commission (%) <input name="commission" type="number" inputmode="decimal" min="0" max="100" step="0.01" required></label>
    <label>Monthly fixed retainer <input name="fee" type="number" inputmode="decimal" min="0" max="1000000000000" step="0.01" required></label>
    <label>Management revenue share (%) <input name="share" type="number" inputmode="decimal" min="0" max="100" step="0.01" required></label>
  </div>
  <button type="submit" class="button dark">Compare monthly fees</button>
  <output aria-live="polite"></output>
</form>
<p>For a manual comparison, multiply room revenue by the applicable percentage divided by 100. Compare the resulting management fee with your monthly retainer. Enter amounts in the selected currency. Estimates exclude taxes, refunds and discounts unless reflected in your inputs.</p>
</section>"""


def render_topic(row, grouped):
    group = row["section"]
    category = row["category"]
    row_id = row["id"]
    headings = {
        "S": ("Where the review starts", "How to measure progress"),
        "T": ("What to demonstrate", "What to verify live"),
        "C": ("What to evaluate", "How to compare results"),
        "V": ("What to confirm with the vendor", "A scenario to test before signing"),
        "I": ("How it works", "What to check"),
    }
    first, second = headings[category]
    sections = [(first, row["lead"]), (second, row["test"])]
    sections.extend(EDITORIAL.get(str(row_id), [SHARED[category]]))
    article = "".join(f"<h2>{escape(heading)}</h2><p>{escape(copy)}</p>" for heading, copy in sections)
    evidence, decision = REVIEW_NOTES[row_id]
    article += f"<h2>What to test on your property</h2><p>{escape(evidence)}</p>"
    article += f"<h2>What to document before rollout</h2><p>{escape(decision)}</p>"
    if row_id == 2:
        article += (ROOT / "components/hotel-distribution-service-topics.template").read_text()
        article += ota_audit()
    if row_id == 360:
        article += (ROOT / "components/hotel-distribution-sales-topics.template").read_text()
    if row_id == 62:
        article += commission_calculator()
    if row_id == 354:
        article += printable_checklist()
    if row_id in EXTERNAL:
        article += f"<h2>Provider documentation</h2><p>{link(*EXTERNAL[row_id])}</p>"
    in_group = grouped[group]
    current = in_group.index(row)
    next_rows = [in_group[(current + offset) % len(in_group)] for offset in range(1, min(4, len(in_group)))]
    related = items([(r["title"], route(r)) for r in next_rows])
    if category == "S":
        related += items(REGIONAL)
    else:
        related += items([(GROUPS[group][0], f"{HUB}#{group}"), ("OTA management for hotels", route(by_id[2]))])
    body = f"""<div class="wrap content" id="details">
      <article>{article}</article>
      <aside class="related" aria-labelledby="related"><h2 id="related">Related pages</h2><ul>{related}</ul></aside>
    </div>"""
    target = "#contact" if category == "S" else "#details"
    label = "Request a distribution review" if category == "S" else "Read the guide"
    if row_id == 2:
        target, label = "#audit", "Request your free audit"
    if row_id == 62:
        target, label = "#compare-fees", "Compare monthly fees"
    cta = f'<a class="button" href="{target}">{label}</a>'
    return page(row["title"], row["title"], row["tagline"], row["lead"], route(row), group, body, cta, interactive=row_id in {2, 62})

def write(path, content):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content, encoding="utf-8")

assert len(ROWS) == len({route(r) for r in ROWS}) == 100
assert all(len(r["title"] + " | Koonafa") < 60 and len(r["tagline"].split()) < 12 for r in ROWS)
by_id = {r["id"]: r for r in ROWS}
grouped = defaultdict(list)
for row in ROWS:
    grouped[row["section"]].append(row)
for row in ROWS:
    write(ROOT / route(row).strip("/") / "index.html", render_topic(row, grouped))
SERVICE_MENU = [
    ("Revenue Management", "Set rates by stay date and measure net revenue after commission, not just room rate", 260, ""),
    ("OTA Management", "Fix listings, content, availability and promotions on Booking.com, Expedia, Agoda and more", 2, ""),
    ("OTA Ads", "Decide when sponsored placements pay back against their acquisition cost", 2, "#ota-ads"),
    ("Express Setup", "Launch a new property on the right OTAs with verified rates, photos and policies", 2, "#express-setup"),
    ("Channel Manager", "Choose and connect the system that keeps inventory and rates in sync across channels", 1, ""),
    ("Booking Engine", "Convert more direct website visitors and reduce dependence on OTA commission", 324, ""),
    ("Sales Support", "Build corporate, travel agent and group account outreach with clear enquiry follow-up", 360, "#sales-support"),
    ("Hotel Audit", "Get a free first review of your OTA listings, rates and channel mix", 2, "#audit"),
    ("Hotel Consultancy", "Plan a pre-opening, turnaround or distribution reset with a clear channel roadmap", 360, "#consultancy"),
]
GROUP_INTROS = {
    "services": "Managed support for OTA listings, rate strategy and channel economics.",
    "technology": "Channel manager, PMS and booking engine guidance, from demo checklists to pricing and integrations.",
    "sales-channels": "How each OTA, GDS, metasearch and wholesale channel connects and where it fits your mix.",
    "platforms": "Independent evaluation guides for individual channel manager and connectivity platforms.",
    "guides": "Plain-language explainers on how OTA bookings, distribution channels and channel managers work.",
}
HUB_FAQ = [
    ("What is hotel distribution?",
     "Hotel distribution is how a hotel makes its rooms available to guests: through online travel agencies (OTAs) such as Booking.com, Expedia and Agoda, global distribution systems (GDS) used by travel agents and corporate buyers, metasearch such as Google Hotel Ads and Trivago, wholesale and B2B partners, and the hotel's own website and booking engine. Good distribution puts the right rate in front of the right guest at the lowest sustainable cost."),
    ("What does a hotel distribution management service do?",
     "It audits where your bookings come from, fixes listing content and rate parity issues, sets rate and availability rules by channel and stay date, connects your property system to a channel manager, and reports net revenue after commission, discounts and cancellations. Koonafa covers OTA management, revenue management, channel manager selection, booking engine review and trade sales support."),
    ("Do I need a channel manager?",
     "Most hotels selling on more than one OTA do. A channel manager updates rates and availability on every connected channel from one place, which reduces overbookings and manual re-keying. What matters is how it connects to your PMS and booking engine, which channels it supports and how quickly a failed update is flagged. Our channel manager guides and demo checklist help you compare options on those points."),
    ("How can a hotel reduce its dependence on OTA commission?",
     "Start by ranking channels by stayed room revenue after commission, hotel-funded discounts and cancellations, not by booking volume. Then strengthen the direct booking engine and rate offer, build corporate, agent and group accounts, and use OTAs for reach rather than as the only source of demand. Koonafa's OTA audit and booking engine reviews are built around this net-revenue view."),
    ("What does Koonafa's free hotel audit include?",
     "It is a first review of your OTA listings and rates. Share your property name, market and priority, and Koonafa reviews how the property appears and prices across the channels you sell on, then suggests where to start. Redact guest details; none are needed."),
    ("Which hotels and markets does Koonafa support?",
     "Koonafa supports independent hotels, resorts, boutique properties and small groups, with regional pages for India, the UAE and Abu Dhabi, plus global distribution guidance. Its operations are anchored in a Dubai hub for the Middle East and GCC and a regional operations and technology centre for South Asia and Asia-Pacific."),
    ("How do I get started?",
     "Tell Koonafa your property type, target source markets and the booking channels you want reviewed, by WhatsApp or email. You will get a recommended starting point, whether that is an OTA audit, a channel manager shortlist or a revenue and rate review."),
]
service_menu = "".join(
    f'<li><a href="{route(by_id[row_id]) + fragment}">'
    f'<strong>{escape(label)}</strong><span>{escape(copy)}</span></a></li>'
    for label, copy, row_id, fragment in SERVICE_MENU
)
directory = "".join(
    f'<section id="{group}" aria-labelledby="{group}-title"><h2 id="{group}-title">{escape(label)}</h2>'
    f'<p class="section-intro">{escape(GROUP_INTROS[group])}</p><ul>' +
    items([(r["title"], route(r)) for r in grouped[group]]) + "</ul></section>"
    for group, (label, _) in GROUPS.items()
)
faq_html = "".join(f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>" for q, a in HUB_FAQ)
hub_body = f"""<section class="hub-intro wrap" aria-labelledby="what-title">
      <h2 id="what-title">Hotel distribution management, built around net revenue</h2>
      <p><strong>Koonafa helps hotels sell more rooms at a lower cost of acquisition.</strong> We review and manage OTA listings, rate and revenue strategy, channel manager and booking engine connectivity, and trade sales, so that every channel earns its place by what it contributes after commission, discounts and cancellations.</p>
      <p>Hotel distribution covers every route a guest can take to book your room: OTAs, GDS, metasearch, wholesalers and your own website. Koonafa works across all of them for independent hotels, resorts and small groups in India, the UAE and international markets.</p>
      <p class="updated">Last reviewed December 2026</p>
    </section>
    <div class="wrap directory" id="topics">
    <section class="distribution-services" id="service-menu" aria-labelledby="service-menu-title">
      <h2 id="service-menu-title">Revenue &amp; Distribution services</h2>
      <nav aria-label="Revenue and Distribution services"><ul>{service_menu}</ul></nav>
    </section>
    <section aria-labelledby="approach-title" class="approach"><h2 id="approach-title">How Koonafa works with your property</h2>
      <ol>
        <li><strong>Audit.</strong> Review listings, rates, availability, cancellation terms and where bookings currently come from.</li>
        <li><strong>Fix.</strong> Correct content, parity gaps and rate plans on the channels that matter most to your source markets.</li>
        <li><strong>Connect.</strong> Select or tune the channel manager, PMS and booking engine so inventory and rates stay in sync.</li>
        <li><strong>Measure.</strong> Report channel performance by net revenue and agree the next change to test.</li>
      </ol>
    </section>
    <nav aria-label="Browse distribution topics"><ul>{items([(label, f"#{group}") for group, (label, _) in GROUPS.items()])}</ul></nav>
    {directory}
    <section aria-labelledby="regional-title"><h2 id="regional-title">Regional support</h2><p class="section-intro">Local OTA, channel and revenue management for Koonafa's core hotel markets.</p><ul>{items(REGIONAL)}</ul></section>
    <section class="hub-faq" id="faq" aria-labelledby="faq-title"><h2 id="faq-title">Hotel distribution: frequently asked questions</h2>{faq_html}</section>
</div>"""
HUB_GRAPH = [
    {"@type": "FAQPage", "@id": BASE + HUB + "#faq",
     "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in HUB_FAQ]},
    {"@type": "Service", "@id": BASE + HUB + "#service", "name": "Hotel distribution management",
     "serviceType": "Hotel distribution, OTA management and revenue management",
     "description": "OTA management, revenue management, channel manager selection, booking engine review and trade sales support for hotels.",
     "provider": {"@type": "Organization", "name": "Koonafa Global", "url": BASE + "/global"},
     "areaServed": ["India", "United Arab Emirates", "Middle East", "South Asia", "Worldwide"],
     "audience": {"@type": "Audience", "audienceType": "Independent hotels, resorts and hotel groups"}},
]
write(SITE / "index.html", page("Hotel Distribution", "Hotel Distribution Management for OTA, GDS and Direct Bookings",
     "Grow net revenue by managing OTA listings, rates, channel connectivity and direct booking in one distribution strategy.",
     "Hotel distribution services: OTA management, revenue strategy, channel manager selection, GDS and direct booking. Request a free OTA and rate audit.",
     HUB, "services", hub_body, '<a class="button" href="#service-menu">See our services</a><a class="button" href="' + route(by_id[2]) + '#audit">Get a free audit</a>',
     seo_title="Hotel Distribution & OTA Management Services | Koonafa", extra_graph=HUB_GRAPH,
     inquiry=("Get your free OTA and rate audit", "Tell us your property type, target markets and the booking channels you want reviewed. Koonafa will recommend where to start.")))
sitemap = '\n'.join(f'  <url><loc>{xml_escape(BASE + path)}</loc></url>' for path in [HUB, *map(route, ROWS)])
write(ROOT / "sitemap-hotel-distribution.xml",
      f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sitemap}\n</urlset>\n')
