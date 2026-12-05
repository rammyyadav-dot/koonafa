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

def page(title, h1, tagline, description, path, group, body, cta, interactive=False):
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
    trails = items(breadcrumb[:-1]) + f'<li aria-current="page">{escape(breadcrumb[-1][0])}</li>'
    h1 = escape(h1)
    description = escape(description, quote=True)
    submit_text = "Hello Koonafa Global, I would like to discuss " + title + "."
    whatsapp = f"https://wa.me/919172712982?text={quote(submit_text)}"
    mail = f"mailto:Hello@koonafa.com?subject={quote(title)}"
    conversion_script = f'<script defer src="{HUB}conversion.js"></script>\n' if interactive else ""
    # The photographs are editorial illustrations for hotel distribution, so the hero is decorative.
    return f"""<!doctype html>
<!-- Generated by scripts/build_hotel_distribution.py -->
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(title)} | Koonafa</title>
  <meta name="description" content="{description}">
  <meta name="robots" content="index,follow,max-image-preview:large">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="website">
  <meta property="og:site_name" content="Koonafa Global">
  <meta property="og:title" content="{escape(title, quote=True)} | Koonafa">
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
        <h2 id="contact-heading">Discuss your distribution brief</h2>
        <p>Share your property type, target markets and the booking channels you want to review.</p>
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
directory = "".join(
    f'<section id="{group}" aria-labelledby="{group}-title"><h2 id="{group}-title">{escape(label)}</h2><ul>' +
    items([(r["title"], route(r)) for r in grouped[group]]) + "</ul></section>"
    for group, (label, _) in GROUPS.items()
)
SERVICE_MENU = [
    ("Revenue Management", "Review rate decisions and net revenue by stay date", 260, ""),
    ("OTA Management", "Review listings, availability and channel economics", 2, ""),
    ("OTA Ads", "Evaluate sponsored OTA placements and acquisition cost", 2, "#ota-ads"),
    ("Express Setup", "Prepare and verify new property listings", 2, "#express-setup"),
    ("Channel Manager", "Compare room inventory and rate connectivity", 1, ""),
    ("Booking Engine", "Review direct website reservations and checkout", 324, ""),
    ("Sales Support", "Structure account outreach and enquiry follow-up", 360, "#sales-support"),
    ("Hotel Audit", "Request a first review of OTA listings and rates", 2, "#audit"),
    ("Hotel Consultancy", "Scope an opening, turnaround or distribution brief", 360, "#consultancy"),
]
service_menu = "".join(
    f'<li><a href="{route(by_id[row_id]) + fragment}">'
    f'<strong>{escape(label)}</strong><span>{escape(copy)}</span></a></li>'
    for label, copy, row_id, fragment in SERVICE_MENU
)
hub_body = f"""<div class="wrap directory" id="topics">
    <section class="distribution-services" id="service-menu" aria-labelledby="service-menu-title">
      <h2 id="service-menu-title">Revenue &amp; Distribution services</h2>
      <nav aria-label="Revenue and Distribution services"><ul>{service_menu}</ul></nav>
    </section>
    <nav aria-label="Browse distribution topics"><ul>{items([(label, f"#{group}") for group, (label, _) in GROUPS.items()])}</ul></nav>
    {directory}
    <section aria-labelledby="regional-title"><h2 id="regional-title">Regional support</h2><ul>{items(REGIONAL)}</ul></section>
</div>"""
write(SITE / "index.html", page("Hotel Distribution", "Hotel Distribution",
     "Manage OTA sales, connectivity and channel costs",
     "Explore OTA management, hotel channel managers, vendor evaluation, GDS, trade distribution and direct bookings.",
     HUB, "services", hub_body, '<a class="button" href="#topics">Explore distribution topics</a>'))
sitemap = '\n'.join(f'  <url><loc>{xml_escape(BASE + path)}</loc></url>' for path in [HUB, *map(route, ROWS)])
write(ROOT / "sitemap-hotel-distribution.xml",
      f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{sitemap}\n</urlset>\n')
