"""Build the Abu Dhabi service directory and its static landing pages."""
import csv
import json
import re
from html import escape
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
HOST = "https://www.koonafa.com"
REGION = "/global/UAE/"
HUB = REGION + "abu-dhabi/"
HUB_FILE = ROOT / HUB.strip("/") / "index.html"
GROUPS = {
    "aviation": ("Aviation & Airline Sales", "/Abu%20Dhabi%2012.jpeg"),
    "hospitality": ("Hotel & Resort Sales", "/hero-infinity-pool.png"),
    "destinations": ("Destinations & Travel Trade", "/hero-beach-resort.png"),
    "distribution": ("Distribution & Travel Technology", "/Dubai%20modern.jpg"),
    "trade": ("Market Entry & Partnerships", "/business-professionals-networking.jpg"),
}

TOURISM_RESULTS = "https://www.mediaoffice.abudhabi/en/tourism/abu-dhabis-culture-and-tourism-sectors-delivered-strong-growth-in-2025-with-26m-visitors/"
TOURISM_STRATEGY = "https://dct.gov.ae/en/who.we.are/tourism.strategy.2030.aspx?sp=true"
INTENT_ORDER = {"Transactional": 0, "Commercial": 1, "Informational": 2}

FORMAT_DETAILS = {
    "airline-gsa": ("Brief the mandate by route", "Start with the flights UAE agents can actually sell. Set out target origins, fare availability and high-priority accounts for each route. Agree who owns post-booking support and how agency activity is reconciled against flown revenue."),
    "cargo-gsa": ("Define which freight your team can accept", "Give the sales team a lane sheet with capacity, acceptance restrictions, cut-offs and exceptions. Label the freight that needs a special handling review. Agree who can release space and who resolves booking changes."),
    "hotel-sales-representation": ("Give each account a reason to book", "A hotel with weekday availability can brief local corporate buyers on eligible rates and booking paths. A hotel with weekend gaps can present a separate leisure or group offer. Give the sales team a calendar showing which dates have room to sell."),
    "hospitality-representation": ("Keep portfolio sales accountable at property level", "Agree a commercial objective for each property and publish a shared account plan. When two hotels fit the same brief, define how the sales team will decide which property to present and how both hotels will see the result."),
    "dmc-representation": ("Send a quote a buyer can use", "Start with one sample itinerary for a realistic party size. Give sellers the operating dates, net pricing basis, languages, exclusions and provisional hold rules. Show how the buyer can get an updated quote when the party size changes."),
    "tourism-board-representation-in-the-middle-east": ("Link visibility to product readiness", "Start by confirming which experiences operators can contract and deliver at the desired time of year. Use that inventory to shape trade training, co-op campaigns and meetings. Ask participating partners to confirm when each product becomes bookable."),
    "resort-representation": ("Build an offer around available rooms", "For a quieter shoulder period, pair available room categories with transfer options, meal plans and clear family occupancy. Confirm which inclusions are guaranteed at the proposed rate and who can approve a sale outside the standard terms."),
    "mice-representation": ("Give planners an offer they can compare", "Put maximum capacities, setup styles, room blocks, transport times and contingency options into a single brief. Capture whether the enquiry is exploratory or has a confirmed date, decision-maker and budget before reserving inventory."),
    "bedbank-marketing-and-distribution": ("Qualify the buyer before sharing inventory", "Check how the account acquires users, where rates may appear and whether affiliates can access them. Start with a controlled range of eligible properties and define who investigates discrepancies before opening the full inventory."),
    "travel-tech-market-entry": ("Design a pilot around a real workflow", "Choose buyers with an identified operational problem and an implementation lead. Agree who supplies test data, which integrations are essential and what successful adoption looks like before the first demo."),
    "airline-route-launch-marketing-in-the-middle-east": ("Brief sellers when the product is ready", "Confirm the saleable schedule, sales channels and connection options with the airline before issuing an agent brief. Track the first agency transactions and review questions about changes and availability while the route is still building demand."),
    "b2b-travel-roadshow-planning": ("Build the meeting calendar around buyer fit", "Collect each buyer’s product interests, source markets and planned decision dates. Match them to relevant suppliers and assign a meeting owner to record what was agreed, who will follow up and by when."),
    "arabian-travel-market-representation": ("Give the stand a commercial job", "Separate pre-booked account meetings from walk-in discovery. Brief the stand team on product eligibility, priorities and the minimum information needed to qualify a lead. Schedule follow-up before the show opens."),
    "airline-gsa-selection": ("Score the shortlist", "Request an account coverage sample, a list of competing mandates and one reporting example from every bidder. Score each against your priority routes before comparing fees."),
    "hotel-representation-selection": ("Review the portfolio overlap", "Ask each bidder which comparable properties it already represents, how accounts are allocated and whether house accounts are excluded from commission."),
    "in-house-vs-hotel-representation": ("Compare coverage and control", "An employee can own a deeper local account relationship and internal reporting. An external team can cover multiple markets with an agreed mandate. Include hiring time, agency travel and house-account exclusions in the same cost model."),
    "gsa-vs-gssa": ("Ask who owns each sale", "Passenger work typically centres on travel sellers and fare access. Freight work centres on forwarders, shipment acceptance and capacity. Use the actual contract to determine which support activities are included."),
    "bedbank-vs-ota": ("Compare the same booking", "Start with the same dates and room type. Subtract commission from the OTA selling rate and compare it with the negotiated wholesale net. Track who can resell the rate and who handles discrepancies."),
    "airline-gsa-reporting": ("Suggested reporting columns", "Reporting period, point of sale, route, agency, tickets issued, refunds, flown revenue, next action and action owner. Reconcile ticketing and settlement sources before calculating performance."),
    "hotel-representation-reporting": ("Suggested reporting columns", "Account, source market, booking ID, stay dates, room nights, cancellation date, net room revenue and house-account flag. Tie recognition to the agreed stay or settlement period."),
    "tourism-campaign-measurement": ("Suggested reporting columns", "Partner, market, campaign activity, itinerary listing, referral URL, referral count and reporting period. Record bookings separately when a partner confirms them."),
    "gsa-proposal-brief": ("Copy this RFP outline", "Territory and route scope. Required agency and distribution coverage. Proposed team and conflicts. Operating and escalation handover. Fee basis and exclusions. Reporting requirements. Launch timetable and sign-off owners."),
    "abu-dhabi-travel-trade-directory": ("Start with official sources", "Use Experience Abu Dhabi for the official destination and visitor ecosystem and the Abu Dhabi Chamber for business information. Verify each organisation’s B2B contact and contracting role directly."),
    "gcc-outbound-campaign-calendar": ("Build backwards from departure", "Set three planning dates for every travel period. Confirm inventory before publishing, activate trade partners while the product is bookable, and stop promotion before the latest workable booking date."),
    "abu-dhabi-outbound-demand": ("Use comparable evidence", "Set one geography and lookback window. Record the dates and coverage for each series. Use your enquiry and trade data to test whether search interest leads to qualified conversations."),
    "gcc-luxury-traveller-research": ("Ask about real enquiries", "Ask an advisor to reconstruct a recent booking: who travelled, which options they rejected, what nearly stopped the sale and which detail secured it. Record separate patterns for families and couples."),
    "auh-route-market-research": ("Distinguish capacity from demand", "A published schedule documents available service. Test likely sales with agency interviews and your own point-of-sale evidence before treating capacity or connections as demand."),
}

RELATED = {
    "airline-gsa": ("airline-gsa-selection", "airline-gsa-reporting", "gsa-proposal-brief"),
    "hotel-sales-representation": ("hotel-representation-selection", "hotel-representation-reporting", "hotel-corporate-account-development"),
    "tourism-board-representation-in-the-middle-east": ("tourism-campaign-measurement", "destination-coop-marketing", "tourism-board-trade-training"),
    "representation-cost-calculator": ("airline-gsa-commission", "airline-gsa-selection", "gsa-proposal-brief"),
}

def calculator():
    fields = (
        ("branch-monthly", "Internal branch monthly cost (AED)", ""),
        ("branch-setup", "Internal branch setup cost (AED)", ""),
        ("agency-monthly", "Monthly representation retainer (AED)", ""),
        ("agency-setup", "Representation setup cost (AED)", ""),
        ("revenue", "Annual commissionable sales (AED)", ""),
        ("commission", "Commission rate (%)", ' max="100"'),
    )
    inputs = "".join(f'<label>{label}<input name="{name}" type="number" min="0" step="0.01"{limit} required></label>'
                     for name, label, limit in fields)
    return (f'<form id="cost-calculator" class="cost-calculator">{inputs}'
            '<button class="btn btn-gold">Compare annual costs</button>'
            '<output aria-live="polite"></output></form>'
            f'<script src="{HUB}cost-calculator.js" defer></script>')

def url(topic):
    return HUB + topic["slug"] + "/"


def list_links(topics):
    links = (f'<li><a href="{url(topic)}">{escape(topic.get("title") or topic["heading"])}</a></li>'
             for topic in topics)
    return '<ul class="service-links">' + "\n".join(links) + "</ul>"


def replace_block(document, label, body, before):
    start = f"<!-- {label} START -->"
    end = f"<!-- {label} END -->"
    block = f"{start}\n{body}\n{end}\n"
    if start in document:
        return re.sub(re.escape(start) + r".*?" + re.escape(end) + r"\n?",
                      lambda _: block, document, flags=re.S)
    if before not in document:
        raise ValueError(f"Missing insertion point for {label}")
    return document.replace(before, block + before, 1)


def directory(topics, legacy):
    navigation = "".join(f'<a href="#{key}">{escape(label)}</a>'
                         for key, (label, _) in GROUPS.items())
    sections = "".join(
        f'<div class="directory-group" id="{key}"><h3>{escape(label)}</h3>'
        f'{list_links(t for t in topics if t["cluster"] == key)}</div>'
        for key, (label, _) in GROUPS.items()
    )
    return f"""<section class="section cream" id="services" aria-labelledby="services-title">
<div class="wrap directory">
<h2 class="heading" id="services-title">Find your Abu Dhabi <em>market entry point.</em></h2>
<p>Explore trade sales, market entry and distribution for aviation, hospitality and destination brands.</p>
<aside class="market-context" aria-labelledby="tourism-demand-title">
<h3 id="tourism-demand-title">Abu Dhabi tourism demand</h3>
<p>Abu Dhabi reported 26.6 million visitors and 5.9 million hotel guests in 2025. India led international hotel source markets with 436,124 hotel guests, up 22% year over year. MICE attracted 2.2 million delegates. <a href="{TOURISM_RESULTS}">2025 tourism results</a></p>
<p>Abu Dhabi’s Tourism Strategy 2030 targets 39.3 million annual visitors. Hotels can use the source-market figures to shortlist trade partners, then validate demand against their own bookings, need dates and net rates. <a href="{TOURISM_STRATEGY}">DCT Tourism Strategy 2030</a></p>
</aside>
<nav class="directory-nav" aria-label="Service categories">{navigation}</nav>
{sections}
<div id="agency"><span id="representation"></span><span id="digital"></span><span id="studio"></span>
<details class="directory-group"><summary>Marketing, digital and creative services</summary>{list_links(legacy)}</details>
</div>
</div></section>"""


def page(topic, related):
    if topic["slug"] == "hotel-ota-management":
        from build_uae_hotel_ota import TOPICS, render
        return render(next(item for item in TOPICS if item["market"] == "Abu Dhabi"))
    title, tagline, approach, audience = (
        topic[key] for key in ("title", "tagline", "action", "audience")
    )
    heading = title
    spec = topic["format"]
    service = spec in {"Service Page", "Event Landing Page"}
    intro = f"For {audience[0].lower() + audience[1:]}."
    desc = f"{title}. {tagline}."
    hero_action = "Discuss your brief" if service else "Read the " + spec.lower()
    canonical = HOST + url(topic)
    group = topic["cluster"]
    label, image = GROUPS[group]
    whatsapp = "https://wa.me/919172712982?text=" + quote(f"Hello Koonafa Global, I’d like to discuss {heading}.")
    crumbs = [("Global", "/global"), ("UAE Markets", REGION), ("Abu Dhabi", HUB), (heading, url(topic))]
    page_node = {"@type": "WebPage", "@id": canonical, "name": title, "url": canonical,
                 "description": desc, "inLanguage": "en"}
    schema = {
        "@context": "https://schema.org",
        "@graph": [page_node,
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": number, "name": crumb, "item": HOST + link}
                for number, (crumb, link) in enumerate(crumbs, 1)
            ]},
        ],
    }
    if service:
        schema["@graph"].append(
            {"@type": "Service", "name": heading, "url": canonical, "description": approach,
             "provider": {"@type": "Organization", "name": "Koonafa Global", "url": HOST + "/global"}})
    if spec == "Calculator":
        extra = calculator()
    elif topic["slug"] in FORMAT_DETAILS:
        h2, copy = FORMAT_DETAILS[topic["slug"]]
        extra = f'<h3>{escape(h2)}</h3><p>{escape(copy)}</p>'
        if spec == "Directory":
            extra += '<p><a href="https://visitabudhabi.ae/">Experience Abu Dhabi</a> · <a href="https://www.abudhabichamber.ae/">Abu Dhabi Chamber</a></p>'
    else:
        extra = ""
    breadcrumb = '<span aria-hidden="true">/</span>'.join(
        f'<a href="{link}">{label}</a>' for label, link in crumbs[:-1]
    ) + '<span aria-hidden="true">/</span><span aria-current="page">' + escape(heading) + '</span>'
    contact = "mailto:Hello@koonafa.com?subject=" + quote(heading + " enquiry")
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(title)}</title>
<meta name="description" content="{escape(desc)}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:title" content="{escape(title)}">
<meta property="og:description" content="{escape(desc)}">
<meta property="og:url" content="{canonical}">
<meta property="og:image" content="{HOST}/og-image.jpg">
<meta property="og:site_name" content="Koonafa Global">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{escape(title)}">
<meta name="twitter:description" content="{escape(desc)}">
<meta name="twitter:image" content="{HOST}/og-image.jpg">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600&amp;family=Plus+Jakarta+Sans:wght@400;500;600;700&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="{REGION}emirates.css">
<link rel="stylesheet" href="{HUB}services.css">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False).replace("<", chr(92) + "u003c")}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="mast"><div class="wrap mast-inner">
<a class="brand" href="/global">KOONAFA<small>Hospitality Marketing &amp; Representation</small></a>
<nav class="primary-nav" aria-label="Main navigation"><a href="/global">Global</a><a href="{HUB}#services">Abu Dhabi Services</a><a href="/reports-and-resources/">Reports &amp; Resources</a><a class="nav-contact" href="#contact">Partner With Us</a></nav>
</div></header>
<main id="main">
<section class="hero service-hero" aria-labelledby="page-title">
<img class="hero-photo" src="{image}" alt="" fetchpriority="high" decoding="async">
<div class="wrap hero-body"><nav class="crumb" aria-label="Breadcrumb">{breadcrumb}</nav>
<p class="eyebrow">{escape(label)}</p>
<h1 id="page-title">{escape(heading)}</h1>
<p class="hero-tag">{escape(tagline)}</p>
<p class="hero-lead">{escape(intro)}</p>
<div class="btns"><a class="btn btn-gold" href="{'#contact' if service else '#scope'}">{hero_action}</a><a class="btn btn-light" href="{whatsapp}">Ask on WhatsApp</a></div>
</div></section>
<section class="section" id="scope"><div class="wrap two-col">
<h2 class="heading">{escape("What to scope" if service else spec)}</h2>
<div class="service-copy"><p>{escape(approach)}.</p>
{extra}
<h3>{"What to prepare" if service else "How to use it"}</h3>
<p>{escape(topic["deliverable"])}</p>
<h3>{"How to review results" if service else "What to verify"}</h3>
<p>{escape(topic["decision"])}</p>
<dl><dt>{"What to measure" if service else "What to check"}</dt><dd>{escape(topic["metric"])}.</dd></dl></div>
</div></section>
<section class="section cream"><div class="wrap">
<h2 class="heading">Related <em>topics.</em></h2>
{list_links(related)}
<div class="crosslinks"><a href="{HUB}#{group}">Explore {escape(label)}</a></div>
</div></section>
<section class="callout" id="contact"><div class="wrap callout-inner">
<div><h2>Tell us about <em>your brief.</em></h2><p>Share your product, target buyers and timeline. Our team can discuss the scope with you.</p></div>
<a class="btn" href="{contact}">Hello@koonafa.com</a></div></section>
</main>
<footer class="service-footer"><div class="wrap">
<a class="brand" href="/global">KOONAFA</a><p>Bespoke Craftsmanship. Global Reach.</p>
<nav class="crosslinks" aria-label="Footer navigation"><a href="/global">Global Services</a><a href="{REGION}">UAE Markets</a><a href="{HUB}#services">Abu Dhabi Services</a><a href="/About">About Us</a><a href="/reports-and-resources/">Reports &amp; Resources</a></nav>
</div></footer>
</body></html>
"""


def read_tsv(name):
    with (ROOT / "config" / name).open(newline="", encoding="utf-8") as source:
        return list(csv.DictReader(source, delimiter="\t"))


def write_redirect(source, target):
    path = ROOT / source.strip("/") / "index.html"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<title>Abu Dhabi | Koonafa Global</title>
<meta name="robots" content="noindex,follow">
<link rel="canonical" href="{HOST}{target}">
<meta http-equiv="refresh" content="0;url={target}">
</head><body><main><p><a href="{target}">Continue to the Abu Dhabi page</a></p></main></body></html>
""", encoding="utf-8")


def write_planning_files(topics):
    matrix = [
        "# Abu Dhabi SEO and Google Ads keyword map",
        "",
        "100 English-language B2B landing pages, ordered by search intent. Transactional pages come first, followed by commercial evaluation and informational pages.",
        "Monthly search volume and a volume-based ranking are pending a dated Google Ads Keyword Planner export. The Abu Dhabi reference shows visitor and hotel demand. Those figures support the market context on the hub.",
        "",
        "| Page # | Primary Target Keyword | Monthly Search Volume | Search Intent | SEO Title Tag (<60 chars) | Conversion Tagline (Hero Subtitle) | Page Format |",
        "| ---: | --- | --- | --- | --- | --- | --- |",
    ]
    for number, topic in enumerate(topics, 1):
        matrix.append(f'| {number} | [{topic["keyword"]}]({HOST}{url(topic)}) | Pending | {topic["intent"]} | {topic["title"]} | {topic["tagline"]} | {topic["format"]} |')
    matrix.extend([
        "", "## Keyword Planner settings", "",
        "Run English Google Search history for December 2025 through November 2026. Export Abu Dhabi and UAE separately since the UAE total includes Abu Dhabi. Use separate exports for other GCC markets and for India when evaluating the source market. Start with the Primary keyword and Close variants columns in the PPC map.",
        "Capture average monthly searches, competition and low/high top-of-page bids with date range, geography and currency. Google groups close variants in historical volume. Record their common bucket once. Keep the original export with the settings and preserve reported ranges as ranges. Sort by volume within each intent tier after import.",
        "The PPC CSV proposes one landing page per intent and exact-match starting keywords for transactional terms. Review commercial terms for a separate test and leave informational pages out of paid targeting. The match types and negative phrases are recommendations for setup. No campaign was created.",
        "",
        "## URL ownership", "",
        "Each row owns one primary keyword and its mapped variants. Brand, regional and product-specific pages can still overlap in Google results. Compare their Search Console queries and landing pages before reallocating any overlapping intent. Superseded Abu Dhabi aliases redirect to the selected canonical URLs.",
        "The existing canonical hub is /global/UAE/abu-dhabi/. The requested /global/UAE/abudhabi alias forwards to it.",
    ])
    (ROOT / "docs/ABU_DHABI_100_SEO_PAGES.md").write_text("\n".join(matrix) + "\n", encoding="utf-8")
    negatives = {
        "aviation": "flight status; air hostess jobs; pilot jobs; cheap flights",
        "hospitality": "hotel jobs; cheap hotels; hotel booking deals; housekeeping jobs",
        "destinations": "tour packages for families; visa application; city tour booking",
        "distribution": "job vacancy; consumer app login; cracked software",
        "trade": "internship; job vacancy; tourist visa application",
    }
    with (ROOT / "docs/ABU_DHABI_PPC_MAP.csv").open("w", newline="", encoding="utf-8") as out:
        writer = csv.writer(out, lineterminator="\n")
        writer.writerow(("Page #", "Campaign", "Ad group", "Primary keyword", "Close variants",
                         "Search intent", "Activation", "Suggested match", "Final URL",
                         "Negative phrase candidates", "Avg monthly searches", "Competition", "Top of page bid low", "Top of page bid high"))
        for number, topic in enumerate(topics, 1):
            intent = topic["intent"]
            paid = intent != "Informational"
            writer.writerow((number, GROUPS[topic["cluster"]][0] if paid else "",
                             topic["title"] if paid else "", topic["keyword"], topic["variants"],
                             intent, {"Transactional": "First test", "Commercial": "Separate evaluation test",
                                      "Informational": "Organic only"}[intent],
                             {"Transactional": "Exact", "Commercial": "Exact first; evaluate phrase separately",
                              "Informational": ""}[intent],
                             HOST + url(topic), negatives[topic["cluster"]] if paid else "", "", "", "", ""))


def build():
    topics = sorted(read_tsv("abu-dhabi-search-map.tsv"), key=lambda topic: INTENT_ORDER[topic["intent"]])
    by_slug = {t["slug"]: t for t in topics}
    aliases = {t["old"]: t["new"] for t in read_tsv("abu-dhabi-aliases.tsv")}
    for key in ("slug", "keyword", "title", "tagline", "action", "deliverable", "decision"):
        if len(topics) != 100 or len({t[key].casefold() for t in topics}) != 100:
            raise ValueError(f"Expected 100 unique Abu Dhabi values for {key}")
    if any(len(t["title"]) >= 60 or len(t["tagline"].split()) >= 12 for t in topics):
        raise ValueError("Abu Dhabi title or tagline exceeds its length limit")
    keyword_owners = {}
    for topic in topics:
        for term in [topic["keyword"], *topic["variants"].split(";")]:
            normalized = " ".join(term.casefold().split())
            if not normalized:
                continue
            owner = keyword_owners.setdefault(normalized, topic["slug"])
            if owner != topic["slug"]:
                raise ValueError(f"Keyword assigned to both {owner} and {topic['slug']}: {term}")
    from build_uae_gsa import existing_page, load as load_gsa
    gsa_edits = {row["path"]: row for row in load_gsa() if row["city"] == "A"}
    for topic in topics:
        preferred = [by_slug[slug] for slug in RELATED.get(topic["slug"], ())]
        peers = [t for t in topics if t["cluster"] == topic["cluster"] and t != topic and t not in preferred]
        path = ROOT / url(topic).strip("/") / "index.html"
        path.parent.mkdir(parents=True, exist_ok=True)
        document = page(topic, (preferred + peers)[:3])
        if url(topic) in gsa_edits:
            document = existing_page(document, gsa_edits[url(topic)])
        path.write_text(document, encoding="utf-8")

    alias_path = REGION + "abudhabi"
    redirects = [f"{alias_path}{suffix} {HUB} 301" for suffix in ("", "/", "/index.html")]
    write_redirect(alias_path, HUB)
    for old, new in aliases.items():
        if old in by_slug or new not in by_slug:
            raise ValueError(f"Invalid Abu Dhabi alternate route {old} -> {new}")
        source = HUB + old
        target = url(by_slug[new])
        redirects.extend(f"{source}{suffix} {target} 301" for suffix in ("", "/", "/index.html"))
        write_redirect(source, target)
    rules = ROOT / "_redirects"
    rule_text = rules.read_text(encoding="utf-8")
    label = "# ABU DHABI KEYWORD ALIASES"
    start, end = label + " START", label + " END"
    block = start + "\n" + "\n".join(redirects) + "\n" + end + "\n"
    if start in rule_text:
        rule_text = re.sub(re.escape(start) + r".*?" + re.escape(end) + r"\n?", lambda _: block, rule_text, flags=re.S)
    else:
        rule_text = rule_text.split(label, 1)[0].rstrip() + "\n\n" + block
    rules.write_text(rule_text, encoding="utf-8")

    legacy = [t for t in read_tsv("abu-dhabi-topics.tsv")
              if t["slug"] not in by_slug and t["slug"] not in aliases]
    hub = HUB_FILE.read_text(encoding="utf-8")
    hub = replace_block(hub, "ABU DHABI SERVICE DIRECTORY", directory(topics, legacy),
                        '<section class="callout" id="contact">')
    HUB_FILE.write_text(hub, encoding="utf-8")

    sitemap = ROOT / "sitemap.xml"
    entries = "\n".join(f"  <url><loc>{HOST}{url(topic)}</loc></url>" for topic in topics + legacy)
    xml = replace_block(sitemap.read_text(encoding="utf-8"), "ABU DHABI SERVICES", entries, "</urlset>")
    sitemap.write_text(xml, encoding="utf-8")
    write_planning_files(topics)


if __name__ == "__main__":
    build()
