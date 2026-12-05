#!/usr/bin/env python3
"""Generate the destination marketing pages, SEO architecture and paid search map."""
import csv
from dataclasses import dataclass
from html import escape as e
import json
import re
from urllib.parse import quote

from build_india import FOOTER, HOST, ROOT, SOCIAL_IMAGE


BASE = "/global/destination-marketing/"
NAMESPACE = "http://www.sitemaps.org/schemas/sitemap/0.9"
INTENTS = {"T": "Transactional", "C": "Commercial", "I": "Informational"}
ALIASES = {
    "destination marketing agency": ["destination marketing companies", "dmo marketing agency",
                                     "destination marketing solutions", "destination marketing group",
                                     "destination sales and marketing group"],
    "destination branding agency": ["destination branding and marketing"],
    "destination branding": ["destination branding strategy", "branding destination tourism",
                             "destination branding in tourism", "tourism branding strategy"],
    "destination advertising agency": ["destination advertising", "dmo advertising"],
    "destination marketing": ["about tourism marketing", "destination marketing in tourism"],
    "destination marketing campaign": ["destination campaigns"],
    "destination marketing plan": ["destination marketing plan pdf", "tourism marketing plan",
                                   "marketing plan for a tourist destination",
                                   "marketing plan for tourism destinations",
                                   "marketing plan for tourism destinations pdf",
                                   "destination marketing plan example",
                                   "marketing plan tourism destination example"],
    "tourism marketing strategies": ["destination marketing strategies", "dmo marketing strategy",
                                     "tourism destination marketing strategy",
                                     "marketing strategies for tourism destinations",
                                     "tourism destination marketing strategy pdf",
                                     "destination marketing ideas", "tourism marketing ideas"],
    "destination marketing organizations": ["dmo destination", "dmo in marketing", "dmo in tourism"],
    "destination management and marketing": ["destination management and marketing in tourism",
                                              "destination management and marketing pdf",
                                              "marketing and managing tourism destinations pdf"],
    "destination promotion strategy": ["destination promotion", "promoting a destination"],
    "best destination marketing campaigns": ["example of destination marketing",
                                             "example of tourism marketing",
                                             "tourism marketing case studies"],
}
PPC_ALIASES = {
    "destination marketing agency": ["destination marketing companies", "dmo marketing agency"],
    "destination advertising agency": ["destination advertising", "dmo advertising"],
}
SOURCES = {
    "destination marketing organizations": (
        "https://www.untourism.int/policy-destination-management", "UN Tourism on destination management"),
    "best destination marketing campaigns": (
        "https://visitfaroeislands.com/en/closedformaintenance/sign-up-for-closed-for-maintenance",
        "Visit Faroe Islands volunteer programme"),
}
EXAMPLES = {
    "best destination marketing campaigns":
        "Visit Faroe Islands’ Closed for Maintenance programme invites volunteers to work on site maintenance. "
        "Evaluate it against site stewardship and volunteer participation. Comparing it with a "
        "ticket campaign on impressions alone would miss the purpose of both projects.",
    "destination marketing plan":
        "Copy these fields for each workstream. Objective, baseline, source market, audience, offer, "
        "supplier, distribution channel, budget, date, approval owner, target and review date. "
        "For a shoulder-season trade pilot, launch only after participating suppliers confirm the quieter dates.",
    "destination tourism referral tracking template":
        "Start a sheet with Placement, Destination URL, utm_source, utm_medium, utm_campaign, "
        "utm_content, Partner, Owner, Launch date and Last verified. Use the placement ID in utm_content "
        "so a trade newsletter and itinerary guide can be distinguished within the same campaign.",
    "tourism destination fact sheet template":
        "Start with Destination, Nearest gateway, Typical transfer, Peak periods, Seasonal access, "
        "Group limits, Accessible options, Enquiry contact, Source and Last checked. "
        "Record airport-to-site transfer assumptions separately for car, coach and public transport.",
}
MARKET_LINKS = (
    ("/gsa/destination-marketing-agency-india.html", "Destination marketing agency in India"),
    ("/global/UAE/dubai/services/tourism-gsa/destination-marketing-agency-uae/", "Destination marketing agency in the UAE"),
)


@dataclass(frozen=True)
class Topic:
    group: str
    intent: str
    keyword: str
    title: str
    tagline: str
    question: str
    approach: str
    measure: str

    @property
    def path(self):
        if self.keyword == "destination marketing":
            return BASE
        slug = re.sub(r"[^a-z0-9]+", "-", self.keyword.lower()).strip("-")
        return f"{BASE}{slug}/"

    @property
    def format(self):
        if self.path == BASE:
            return "Pillar & Directory"
        if self.intent == "T":
            return "Service Page"
        if self.keyword == "best destination marketing campaigns":
            return "Comparison"
        if "template" in self.title.lower():
            return "Template & Guide"
        return "Guide"


def load_topics(metrics):
    topics = []
    group = None
    for line in (ROOT / "config/destination-marketing-topics.txt").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        if line.startswith("["):
            group = line[1:-1]
            continue
        topics.append(Topic(group, *(part.strip() for part in line.split("|"))))
    for field in ("keyword", "path", "title", "tagline", "question", "approach", "measure"):
        assert len({getattr(topic, field).lower() for topic in topics}) == len(topics) == 100, field
    assert all(0 < len(topic.title) < 60 and 0 < len(topic.tagline.split()) < 12 for topic in topics)
    assert all(topic.group and topic.intent in INTENTS for topic in topics)
    owned = [keyword.lower() for topic in topics for keyword in [topic.keyword, *ALIASES.get(topic.keyword, [])]]
    assert len(set(owned)) == len(owned), "A query is assigned to multiple pages"
    return sorted(topics, key=lambda topic: (
        topic.intent == "I", -int(metrics.get(topic.keyword.lower(), [-1])[0])))


def link(path, label):
    return f'<a href="{e(path)}">{e(label)}</a>'


def links(items):
    return "<ul>" + "".join(f"<li>{link(path, title)}</li>" for path, title in items) + "</ul>"


def render_hub_editorial(cta):
    return f"""<section class="section" aria-labelledby="destination-marketing-overview">
<div class="wrap destination-copy">
<h2 id="destination-marketing-overview">What is destination marketing?</h2>
<p>Destination marketing gives travellers a reason to choose a place and a practical way to visit. It aligns the destination brand, visitor experiences, travel trade and consumer campaigns around a shared objective. For a tourism board, that objective might be more overnight stays, stronger shoulder-season demand or wider spending across local businesses.</p>
<p>Koonafa Global helps tourism boards, destination management organisations (DMOs), attractions and hospitality partners develop source-market strategies, prepare products for the travel trade and plan campaigns with measurable outcomes.</p>
<nav class="hub-guide-nav" aria-label="On this page">
<a href="#source-markets">Choose source markets</a>
<a href="#travel-trade">Build bookable itineraries</a>
<a href="#measurement">Measure campaigns</a>
</nav>
</div>
</section>
<section class="section cream" aria-labelledby="guides-heading">
<div class="wrap destination-copy hub-guides">
<h2 id="guides-heading">Destination marketing guides</h2>
<article id="source-markets" aria-labelledby="source-markets-heading">
<h3 id="source-markets-heading">How to choose a tourism source market</h3>
<p>Start with the outcome you need and the dates you can serve. Compare origin markets on current guest nights, spend, travel time, air or rail access and the fit between the visitors you want to attract and the experiences you can deliver. Check the booking window against the date your partners can release inventory.</p>
<p>For a region looking to fill midweek rooms, test a short-stay segment that can travel midweek. Verify rail schedules, opening days and rates before briefing buyers. Interview tour operators about what stalls a sale, then test one itinerary with a small group of partners before committing to a broader campaign.</p>
<p><a href="{BASE}destination-marketing-research/">Plan your source-market research</a> · <a href="{BASE}destination-marketing-international/">Evaluate international markets</a></p>
</article>
<article id="travel-trade" aria-labelledby="travel-trade-heading">
<h3 id="travel-trade-heading">How to turn destination interest into bookable itineraries</h3>
<p>Give tour operators and travel advisors a sample itinerary they can quote. Include a realistic journey time between stops, the dates each experience operates, net rates, group sizes, accessibility details, cancellation terms and a named contact for changes. Ask a buyer to quote the itinerary using only the information in the pack.</p>
<p>For a heritage trail, check timed entry and guide availability before promising a departure. Agree who can confirm a booking when a site closes or capacity changes. A trade training session or roadshow can then focus on selling the itinerary, with follow-up assigned to the partner who owns the next quote or listing.</p>
<p><a href="{BASE}tourism-trade-sales-enablement-playbook/">Build a travel trade sales pack</a> · <a href="{BASE}tourism-board-roadshow-planning/">Plan a tourism roadshow</a></p>
</article>
<article id="measurement" aria-labelledby="measurement-heading">
<h3 id="measurement-heading">How to measure a destination marketing campaign</h3>
<p>Set the baseline before launch. If the goal is off-season room nights, compare the same weeks year over year and ask partners to report by stay date and source market. Document changes in air capacity, event schedules and hotel supply that might influence the comparison.</p>
<ul>
<li><strong>Consumer demand.</strong> Track itinerary engagement and referrals to live booking pages with agreed campaign tags.</li>
<li><strong>Travel trade sales.</strong> Track qualified enquiries, newly listed products and partner-confirmed bookings, with a named owner for each figure.</li>
<li><strong>Destination outcomes.</strong> Review overnight stays, spend or visitor distribution alongside partner capacity and resident feedback.</li>
</ul>
<p>Agree the reporting window and which partners can share aggregate booking data. Report confirmed bookings where the evidence supports it and label estimated results clearly.</p>
<p><a href="{BASE}destination-marketing-measurement-framework/">Build a campaign scorecard</a> · <a href="{BASE}tourism-visitor-dispersion-metrics/">Measure where visitors go</a></p>
</article>
</div>
</section>
<section class="section" aria-labelledby="destination-faq">
<div class="wrap destination-copy">
<h2 id="destination-faq">Questions tourism teams ask</h2>
<h3>How does destination marketing fit into destination management?</h3>
<p>Marketing builds demand through positioning, promotion and distribution. Destination management brings together the organisations responsible for the visitor experience, infrastructure and community priorities. UN Tourism describes DMOs as coordinating these activities under a shared destination strategy. <a href="https://www.untourism.int/policy-destination-management">UN Tourism destination management guidance</a></p>
<h3>When should a tourism board bring in an agency?</h3>
<p>Bring in specialist support when you need source-market research, trade access or campaign delivery that your team cannot cover internally. Give agencies the same brief and ask each to propose a pilot with specific outputs, approval responsibilities and reporting. <a href="{BASE}destination-marketing-agency/">Scope an agency brief</a></p>
<h3>What should be in the first marketing brief?</h3>
<p>Share the destination, priority travel periods, intended visitors, available experiences, partner commitments and one measurable objective. Include budget and approval deadlines when available so the proposal can be scoped around them.</p>
</div>
</section>
<section class="section hub-brief" aria-labelledby="destination-brief">
<div class="wrap destination-copy">
<h2 id="destination-brief">Discuss your destination marketing brief</h2>
<p>Tell Koonafa Global which travellers you want to reach, when they should visit and what they can book. We can help shape the market, trade and campaign scope.</p>
<a class="btn btn-soft" href="{e(cta)}">Discuss your brief on WhatsApp</a>
</div>
</section>"""


def render(topic, topics):
    title, tagline = e(topic.title), e(topic.tagline)
    url = HOST + topic.path
    description = f"{topic.tagline} {topic.question}"
    description = re.sub(r"\s+\S*$", "", description[:156]) + "…" if len(description) > 156 else description
    if topic.path == BASE:
        description = "Destination marketing for tourism boards, DMOs and attractions. Plan source markets, build bookable itineraries and measure campaigns with Koonafa Global."
    group = [candidate for candidate in topics if candidate.group == topic.group and candidate != topic]
    related = sorted(group, key=lambda candidate: abs(topics.index(candidate) - topics.index(topic)))[:3]
    directory = ""
    if topic.path == BASE:
        for name in dict.fromkeys(candidate.group for candidate in topics):
            directory += f"<h3>{e(name)}</h3>" + links((p.path, p.title) for p in topics if p.group == name and p != topic)
        directory = f'<section id="topics" class="section cream"><div class="wrap directory"><h2>Explore destination marketing topics</h2>{directory}</div></section>'
    example = f'<h2>Put it into practice</h2><p>{e(EXAMPLES[topic.keyword])}</p>' if topic.keyword in EXAMPLES else ""
    source = f'<p>{link(*SOURCES[topic.keyword])}</p>' if topic.keyword in SOURCES else ""
    other = links(MARKET_LINKS) if topic.keyword == "destination marketing agency" else ""
    brief = quote(f"Hello Koonafa, I’d like to discuss {topic.keyword}. Our destination or product is: ")
    cta = f'https://wa.me/919172712982?text={brief}'
    breadcrumbs = [("Global Services", "/global"), ("Destination Marketing", BASE)]
    if topic.path != BASE:
        breadcrumbs.append((topic.title, topic.path))
    schema = json.dumps({
        "@context": "https://schema.org",
        "@graph": [
            {"@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": position, "name": text, "item": HOST + path}
                for position, (text, path) in enumerate(breadcrumbs, 1)]},
            {"@type": "WebPage", "@id": url, "url": url, "name": topic.title, "description": description,
             "publisher": {"@type": "Organization", "name": "Koonafa Global", "url": HOST + "/global"}},
        ],
    }).replace("<", "\\u003c")
    editorial = render_hub_editorial(cta) if directory else f"""<section class="section"><div class="wrap destination-copy">
<h2>{e(topic.question)}</h2><p>{e(topic.approach)}</p>
<h2>{"How to evaluate the results" if topic.intent != "I" else "What to check"}</h2><p>{e(topic.measure)}</p>
{example}{source}{other}
</div></section>"""
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{e(description)}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Koonafa Global">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{e(description)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{HOST + SOCIAL_IMAGE}">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600&family=Montserrat:wght@400;500;600&display=swap">
<link rel="stylesheet" href="/reports-and-resources/reports.css">
<link rel="stylesheet" href="{BASE}destination.css">
<link rel="stylesheet" href="/global-footer.css">
<script type="application/ld+json">{schema}</script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="mast"><div class="wrap mast-inner">
<a class="brand" href="/">Koonafa<small>Global</small></a>
<nav class="destination-nav" aria-label="Main navigation">{link('/global', 'Global Services')}{link(BASE, 'Destination Marketing')}{link('/reports-and-resources/', 'Reports & Resources')}{link('/global#contact', 'Contact')}</nav>
</div></header>
<main id="main">
<section class="hero hero-page"><div class="wrap">
<nav class="crumb" aria-label="Breadcrumb">{link('/global', 'Global Services')} <span aria-hidden="true">/</span> {link(BASE, 'Destination Marketing') if topic.path != BASE else '<span aria-current="page">Destination Marketing</span>'}</nav>
<h1>{title}</h1>
<p class="hero-lead">{tagline}</p>
<a class="btn btn-light" href="{e(cta)}">Discuss your brief on WhatsApp</a>
{"<a class='btn btn-light' href='#topics'>Browse topics</a>" if directory else ""}
</div></section>
{editorial}
{directory}
<aside class="section cream"><div class="wrap destination-copy">
<h2>Continue exploring</h2>{links((p.path, p.title) for p in related)}
<p>{link('/global#contact', 'See Koonafa Global contact options')}</p>
</div></aside>
</main>
{FOOTER}
</body>
</html>
"""


def write_maps(topics, metrics):
    table = [
        "# Koonafa Global destination marketing SEO map",
        "",
        "Planner source: supplied December 5, 2026 extract, November 2025 to October 2026. Bid currency INR. "
        "The extract does not establish location, language or network settings. Commercial and transactional "
        "pages precede informational pages. Within each priority, known higher search volumes appear first.",
        "",
        f"{sum(topic.keyword.lower() in metrics for topic in topics)} primary keywords have reported Planner metrics. "
        "Unverified means the primary query was absent from the extract. No estimates were inferred from synonyms. "
        "The Bodhgaya export is outside this site's scope.",
        "",
        "| Page # | Primary Target Keyword | Monthly Search Volume | Search Intent | SEO Title Tag (<60 chars) | Conversion Tagline (Hero Subtitle) | Page Format |",
        "| ---: | --- | ---: | --- | --- | --- | --- |",
    ]
    for index, topic in enumerate(topics, 1):
        volume = metrics.get(topic.keyword.lower(), ["Unverified"])[0]
        table.append(f"| {index} | {topic.keyword} | {volume} | {INTENTS[topic.intent]} | {topic.title} | {topic.tagline} | [{topic.format}]({HOST + topic.path}) |")
    table.extend([
        "", "## Ownership and launch notes", "",
        "Use one organic owner per intent. Regional agency terms remain on the India and UAE pages linked from the global agency page. "
        "Use the existing representation routes for local GSA and hotel representation terms. "
        "Treat spelling, PDF and overlapping planning queries as clusters rather than separate landing pages. "
        "Live query-to-URL overlap requires Search Console performance data after rollout.",
        "", "| Primary owner | Synonyms assigned to the same page |", "| --- | --- |",
    ])
    table.extend(f"| {topic.keyword} | {', '.join(ALIASES[topic.keyword])} |"
                 for topic in topics if ALIASES.get(topic.keyword))
    table.extend([
        "", "## Paid search mapping", "",
        "Use the companion CSV as a planning sheet. Start with exact match for verified agency, DMC and paid-media acquisition terms. "
        "Review search terms before expanding to phrase match or promoting hold rows. Exclude research, employment, definitions, "
        "templates and consumer bookings from acquisition ad groups. Review cross-negatives before launch. "
        "Top-of-page bid ranges are historical estimates, not bids or forecasts. Choose campaign geographies and re-run Planner "
        "for those settings before allocating spend. Use qualified enquiry as the primary conversion and a WhatsApp click as a secondary signal.",
    ])
    (ROOT / "docs/DESTINATION_MARKETING_100_SEO_PAGES.md").write_text("\n".join(table) + "\n")
    with (ROOT / "docs/DESTINATION_MARKETING_PPC_MAP.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["Page", "Campaign", "Ad group", "Keyword", "Intent", "Avg monthly searches",
                         "Competition", "Competition index", "Top of page bid low INR", "Top of page bid high INR",
                         "Suggested match", "Status", "Landing page", "Negatives"])
        launch = {"destination marketing agency", "destination branding agency", "destination advertising agency",
                  "destination management company marketing", "digital marketing for tourist attractions"}
        negatives = "jobs; salary; careers; course; degree; definition; pdf; ppt; template; free; package deals"
        for index, topic in enumerate(topics, 1):
            for keyword in [topic.keyword, *PPC_ALIASES.get(topic.keyword, [])]:
                values = metrics.get(keyword.lower(), ["", "", "", "", ""])
                values = ["" if value == "NaN" else value for value in values]
                is_launch = topic.keyword in launch and bool(values[0]) and int(values[0]) > 0
                status = "Launch candidate" if is_launch else "Organic only" if topic.intent == "I" else "Hold"
                campaign = "B2B Destination Marketing" if topic.intent != "I" else ""
                writer.writerow([index, campaign, topic.keyword if campaign else "", keyword,
                                 INTENTS[topic.intent], *values, "Exact" if is_launch else "",
                                 status, HOST + topic.path, negatives if campaign else ""])


def write_sitemap(topics):
    filename = "sitemap-destination-marketing.xml"
    lines = ['<?xml version="1.0" encoding="UTF-8"?>', f'<urlset xmlns="{NAMESPACE}">']
    lines.extend(f"  <url><loc>{HOST + topic.path}</loc></url>" for topic in topics)
    (ROOT / filename).write_text("\n".join([*lines, "</urlset>", ""]))
    index = ROOT / "sitemap-index.xml"
    sitemap = f"  <sitemap><loc>{HOST}/{filename}</loc></sitemap>"
    contents = index.read_text()
    if sitemap not in contents:
        index.write_text(contents.replace("</sitemapindex>", f"{sitemap}\n</sitemapindex>"))


def main():
    metrics = json.loads((ROOT / "config/destination-planner.json").read_text())
    topics = load_topics(metrics)
    for topic in topics:
        target = ROOT / topic.path.lstrip("/") / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(topic, topics), encoding="utf-8")
    write_sitemap(topics)
    write_maps(topics, metrics)
    print(f"Generated {len(topics)} destination pages.")


if __name__ == "__main__":
    main()
