"""Build Dubai and Abu Dhabi GSA content, canonical directory and keyword maps."""
import csv
import json
import re
from html import escape, unescape
from urllib.parse import quote

from build_uae_gsa import BASE, DIRECTORY, ROOT, link, links, page, slug, update_block, write

HUB = "/uae-gsa/"
MARKETS = {
    "dubai": "Dubai",
    "abu-dhabi": "Abu Dhabi",
    "guides-comparisons": "Guides & Comparisons",
}
INTENTS = {"Transactional": 0, "Commercial": 1, "Informational": 2}
KEYWORD_PLANNER = "https://support.google.com/google-ads/answer/3022575"
IATA_BSP = ("IATA Billing & Settlement Plan", "https://www.iata.org/en/services/finance/bsp")
IATA_CASS = ("IATA Cargo Accounts Settlement Systems", "https://www.iata.org/en/services/finance/cass/")
DUBAI_AIRPORTS = ("Dubai Airports fact file", "https://media.dubaiairports.ae/dubai-airports-main-fact-file/")
ABU_DHABI_AIRPORTS = ("Abu Dhabi Airports cargo", "https://adairports.ae/en/services/cargo")
SOURCES = {
    "10": [DUBAI_AIRPORTS, ABU_DHABI_AIRPORTS, IATA_CASS],
    "34": [IATA_BSP], "35": [IATA_BSP], "51": [DUBAI_AIRPORTS, ABU_DHABI_AIRPORTS],
    "53": [IATA_BSP, IATA_CASS], "72": [IATA_CASS],
    "75": [DUBAI_AIRPORTS], "76": [ABU_DHABI_AIRPORTS],
    "93": [DUBAI_AIRPORTS, ABU_DHABI_AIRPORTS],
    "96": [IATA_BSP], "99": [DUBAI_AIRPORTS, ABU_DHABI_AIRPORTS],
}
CITY_FAQ = {
    "1": [
        ("How do passenger GSA and cargo GSSA mandates differ?",
         "Passenger mandates focus on agency and corporate sales and may include carrier-approved ticketing support. Cargo mandates focus on freight accounts, capacity and shipment support. Define the appointed parties and handling authority in writing."),
        ("Can an airline build Dubai sales before launching flights?",
         "An offline sales brief can cover trade education and agency account development. Any ticket sales through interline or special prorate arrangements depend on the carrier’s approved fare, distribution and servicing setup."),
        ("How do I request a Dubai GSA proposal?",
         "Email Hello@koonafa.com with your product, target accounts and launch timeline. Include any existing UAE agreements and the decisions the representative would be authorised to make."),
    ],
    "2": [
        ("Can a GSA support Abu Dhabi institutional procurement?",
         "A representative can support buyer research and proposal preparation. Eligibility, supplier registration and submission authority depend on the buyer and principal’s arrangements."),
        ("Does an Abu Dhabi GSA replace existing tour operator contracts?",
         "The mandate can reserve existing accounts and add coverage for agreed segments. Set out account ownership, booking support and commercial credit before launch."),
        ("Who handles AUH ticketing and cargo settlement?",
         "Identify the authorised entities for ticket issuance, refunds and freight billing in the mandate. Any IATA BSP or CASS participation should be confirmed with the carrier and participating entities."),
    ],
}
CITY_MANDATE = {
    "1": """
<h3>Passenger airline and air cargo sales at DXB and DWC</h3>
<p>Define which routes and fare products the Dubai trade can sell, including offline itineraries where approved. A cargo brief should identify gateways, lanes, forwarder accounts, cargo types and the process for releasing unsold allotments.</p>
<h3>Luxury hotels, resorts and overseas DMCs</h3>
<p>Prepare quote-ready room and ground programmes for retail agencies, corporate travel managers and wholesale partners. Share net terms, blackout dates, family rooming rules and escalation contacts before launching trade outreach.</p>
<h3>Destination promotion through the Dubai trade</h3>
<p>Use product workshops, roadshows and familiarisation trips to put a sellable itinerary in front of shortlisted buyers. Agree how each invited buyer will follow up and how subsequent enquiries will be attributed.</p>
<h3>Compare a Dubai GSA mandate with a branch</h3>
<p>Compare the models using the same scope and assumptions for staffing, systems, sales activity and service coverage. Define which accounts the principal retains and confirm the licensing and contracting arrangements before signing.</p>
<h3>From rate positioning to account production</h3>
<ol><li>Audit rates and inventory against comparable offers for the intended Dubai buyer.</li><li>Test a fare bulletin, net rate or sample package with a small set of agencies before expanding distribution.</li><li>Review qualified opportunities, confirmed bookings and realised revenue in a single reporting cadence.</li></ol>
<p>Ask prospective partners for relevant references, a portfolio-conflict policy and a sample report. Koonafa Global is an independent commercial representation agency. Carrier approvals and any regulated activity remain subject to the applicable arrangements.</p>
""",
    "2": """
<h3>Institutional, corporate and outbound leisure buyers</h3>
<p>Map Abu Dhabi institutional buyers by supplier eligibility and approval cycle. Give leisure agencies a separate set of offers covering family room configurations, private transfers and the details needed to quote a multi-generational itinerary.</p>
<h3>Passenger airline and cargo representation at AUH</h3>
<p>Identify the fares, group requests and servicing tasks an agency can handle for Zayed International Airport routes. For freight, match available bellyhold or freighter capacity to a forwarder’s lane, cut-off and commodity requirements.</p>
<h3>Island resorts, luxury hotels and overseas DMCs</h3>
<p>Prepare rates and inclusions for both travel trade buyers and corporate procurement. Test resort transfers, family occupancy and availability on one sample itinerary before expanding distribution.</p>
<h3>Institutional MICE and destination promotion</h3>
<p>Qualify congress and delegation briefs using venue capacity, room blocks, ground moves and buyer approval dates. Use trade showcases to engage agencies that can realistically quote and deliver the programme.</p>
<h3>Build an Abu Dhabi onboarding plan</h3>
<ol><li>Review demand by account type and set the launch scope for the principal’s product.</li><li>Document commercial authority and test an agency quote, institutional submission or cargo handoff.</li><li>Review buyer activity, RFPs and confirmed production by channel alongside unresolved exceptions.</li></ol>
<p>Koonafa Global is an independent commercial representation agency. Confirm procurement eligibility, local authority and carrier or provider approvals for the scope under consideration.</p>
""",
}
CITY_DESCRIPTIONS = {
    "1": "Scope GSA representation in Dubai for airlines, cargo carriers, hotels and DMCs. Plan travel trade sales, agency onboarding and reporting.",
    "2": "Scope GSA representation in Abu Dhabi for aviation, cargo and hospitality. Plan AUH trade coverage, institutional outreach and account development.",
}


def load_rows():
    with (ROOT / "config/uae-gsa-dual-hub.tsv").open() as source:
        rows = list(csv.DictReader(source, delimiter="\t"))
    assert len(rows) == 100
    assert len({row["id"] for row in rows}) == len({slug(row["keyword"]) for row in rows}) == 100
    terms = {}
    for row in rows:
        assert 0 < len(row["title"]) < 60 and 0 < len(row["tagline"].split()) < 12, row["id"]
        row["path"] = row["canonical"] or f'{HUB}{row["market"]}/{slug(row["keyword"])}/'
        for keyword in [row["keyword"], *row["aliases"].split(";")]:
            if term := slug(keyword):
                assert terms.setdefault(term, row["path"]) == row["path"], term
    assert len({row["path"] for row in rows}) == 100
    assert len({row["title"] for row in rows}) == 100
    return sorted(rows, key=lambda row: (INTENTS[row["intent"]], -int(row["brief_volume"] or 0), int(row["id"])))


def with_city_faq(document, faq):
    def add_faq(match):
        graph = json.loads(match[1])
        entities = [entry for entry in graph["@graph"] if entry["@type"] != "FAQPage"]
        entities.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": question, "acceptedAnswer": {"@type": "Answer", "text": answer}}
            for question, answer in faq
        ]})
        graph["@graph"] = entities
        schema = json.dumps(graph, ensure_ascii=False, separators=(",", ":")).replace("<", chr(92) + "u003c")
        return f'<script type="application/ld+json">{schema}</script>'

    return re.sub(r'<script type="application/ld\+json">(.*?)</script>', add_faq, document, count=1, flags=re.S)


def section(row, lookup):
    related = [(MARKETS[row["market"]], f'{HUB}{row["market"]}/')]
    if row["parent"]:
        parent = lookup[row["parent"]]
        related.insert(0, (parent["title"], parent["path"]))
    related.extend(SOURCES.get(row["id"], []))
    detail = CITY_MANDATE.get(row["id"], "")
    if faq := CITY_FAQ.get(row["id"]):
        detail += "<h3>Frequently asked questions</h3><dl>" + "".join(
            f"<dt>{escape(question)}</dt><dd>{escape(answer)}</dd>" for question, answer in faq
        ) + "</dl>"
        related.extend((lookup[key]["title"], lookup[key]["path"])
                       for key in (("3", "4", "13", "52") if row["id"] == "1" else ("5", "6", "19", "27", "51")))
    return f'''<section class="section" aria-labelledby="uae-gsa-brief"><div class="wrap shell">
<h2 id="uae-gsa-brief">{escape(row["title"].split(" | ")[0])}</h2>
<p>{escape(row["answer"])}</p>
<h3>What to prepare</h3><p>{escape(row["preparation"])}</p>
<h3>How to assess delivery</h3><p>{escape(row["evaluation"])}</p>
{detail}{links(related)}</div></section>'''


def enrich(row, document, content):
    canonical = re.search(r'<link rel="canonical" href="([^"]+)"', document)
    assert canonical and unescape(canonical[1]) == BASE + row["path"], row["path"]
    document, count = re.subn(r"<title>.*?</title>", lambda _: f'<title>{escape(row["title"])}</title>',
                              document, count=1, flags=re.S)
    assert count == 1, row["path"]
    document = re.sub(r'(<meta (?:property|name)="(?:og:title|twitter:title)" content=")[^"]*(")',
                      lambda match: match[1] + escape(row["title"], quote=True) + match[2], document)
    # Older templates have different hero markup. Preserve their CTA and heading.
    tagline = re.compile(r'(<p class="(?:punch|hero-tag|gsa-tagline)">).*?(</p>)', re.S)
    document, count = tagline.subn(lambda match: match[1] + escape(row["tagline"]) + match[2], document, count=1)
    if not count:
        document, count = re.subn(r"</h1>(?:\s*<!-- UAE DUAL-HUB TAGLINE START -->.*?<!-- UAE DUAL-HUB TAGLINE END -->)?",
                                   lambda _: '</h1>\n<!-- UAE DUAL-HUB TAGLINE START -->'
                                             f'<p>{escape(row["tagline"])}</p><!-- UAE DUAL-HUB TAGLINE END -->',
                                   document, count=1, flags=re.S)
    assert count == 1, row["path"]
    if faq := CITY_FAQ.get(row["id"]):
        document = with_city_faq(document, faq)
        document = re.sub(r'(<meta (?:property|name)="(?:description|og:description|twitter:description)" content=")[^"]*(")',
                          lambda match: match[1] + escape(CITY_DESCRIPTIONS[row["id"]], quote=True) + match[2],
                          document)
    return update_block(document, "UAE DUAL-HUB BUYER BRIEF", content, "</main>")


def render(title, tagline, path, description, content, action=None):
    # Share the UAE GSA directory template and its brand assets.
    document = page(title, tagline, path, description, content, hero=False).replace("<body>", '<body class="gsa-dual-hub">', 1)
    if action:
        href, label = action
        document = document.replace('href="#markets" class="button">Explore GSA services',
                                    f'href="{href}" class="button">{label}', 1)
    return document


def build_pages(rows):
    lookup = {row["id"]: row for row in rows}
    for row in rows:
        target = ROOT / row["path"].strip("/") / "index.html"
        content = section(row, lookup)
        if row["canonical"]:
            write(target, enrich(row, target.read_text(), content))
            continue
        subject = quote(row["title"])
        contact_label = "Discuss the brief" if row["intent"] != "Informational" else "Ask about the research"
        content += f'''<section class="inquiry" id="contact"><div class="wrap"><h2>{contact_label}</h2>
<p>Share your product, sales market and the decision you are working on.</p>
<div class="actions"><a class="button dark" href="https://wa.me/919172712982?text={subject}">Ask on WhatsApp</a>
<a class="button" href="mailto:Hello@koonafa.com?subject={subject}">Email Koonafa</a></div></div></section>'''
        description = CITY_DESCRIPTIONS.get(row["id"], row["answer"])
        document = render(row["title"], row["tagline"], row["path"], description, content, ("#contact", contact_label))
        if faq := CITY_FAQ.get(row["id"]):
            document = with_city_faq(document, faq)
        write(target, document)

    market_links = links([(label, f"{HUB}{key}/") for key, label in MARKETS.items()])
    for key, label in MARKETS.items():
        listings = []
        for intent in INTENTS:
            items = [(row["title"], row["path"]) for row in rows if row["market"] == key and row["intent"] == intent]
            if items:
                listings.append(f'<section class="gsa-market"><h2>{intent} topics</h2>{links(items)}</section>')
        content = f'<div class="wrap directory" id="markets"><nav aria-label="GSA topics">{market_links}</nav>{"".join(listings)}</div>'
        path = f"{HUB}{key}/"
        write(ROOT / path.strip("/") / "index.html",
              render(f"UAE GSA | {label}", "Find the right scope for your UAE mandate", path,
                     f"Explore Koonafa Global’s UAE GSA topics for {label}.", content, ("#markets", "Browse topics")))
    write(ROOT / HUB.strip("/") / "index.html",
          render("Dubai & Abu Dhabi GSA | Koonafa Global", "Build your UAE sales mandate around each market", HUB,
                 "Explore Dubai and Abu Dhabi GSA services, buyer guides and comparisons.",
                 f'<div class="wrap directory" id="markets"><h2>Browse the UAE GSA brief</h2>{market_links}</div>',
                 ("#markets", "Browse markets")))
    directory = ROOT / DIRECTORY.strip("/") / "index.html"
    block = f'<section class="section"><div class="wrap"><h2>Dubai and Abu Dhabi GSA</h2><p>{link("Explore the dual-hub directory", HUB)}</p>{market_links}</div></section>'
    write(directory, update_block(directory.read_text(), "UAE DUAL-HUB NAVIGATION", block, "</main>"))

    paths = [HUB, *(f"{HUB}{key}/" for key in MARKETS), *(row["path"] for row in rows if not row["canonical"])]
    sitemap = ROOT / "sitemap.xml"
    xml = "\n".join(f"<url><loc>{BASE}{path}</loc></url>" for path in paths)
    write(sitemap, update_block(sitemap.read_text(), "UAE DUAL-HUB GSA", xml, "</urlset>"))


def cell(value):
    return value.replace("|", "\\|")


def write_planning_files(rows):
    headings = ["Page #", "Primary Target Keyword", "Monthly Search Volume", "Search Intent",
                "SEO Title Tag (<60 chars)", "Conversion Tagline (Hero Subtitle)", "Page Format"]
    matrix = [
        "# Dubai and Abu Dhabi GSA SEO Matrix", "",
        "Transactional and commercial intents come first. Page numbers follow the original brief. Titles link to their canonical destinations.", "",
        "Volumes marked *Brief* are unverified figures from the supplied matrix. A dash indicates no applicable figure. "
        "The brief supplied no native Google Ads export, measurement window, location settings or network settings. "
        "Revised keywords have no carryover volumes.", "",
        "| " + " | ".join(headings) + " |", "| " + " | ".join("---" for _ in headings) + " |",
    ]
    for row in rows:
        volume = f'{int(row["brief_volume"]):,} (Brief)' if row["brief_volume"] else "—"
        title = f'[{cell(row["title"])}]({BASE}{row["path"]})'
        matrix.append("| " + " | ".join([row["id"], cell(row["keyword"]), volume, row["intent"], title, cell(row["tagline"]), row["format"]]) + " |")
    matrix.extend(["", "## Keyword Planner and PPC", "",
                   "Import the seed CSV into Keyword Planner. Begin with UAE, Google Search and a common 12-month window. "
                   "Run Dubai and Abu Dhabi separately wherever the account supports those locations. Record geography, language, network, "
                   "date range and export date before adding average monthly searches, competition and top-of-page bid ranges. "
                   f"Google aggregates historical searches for keywords and close variants. [Keyword Planner metrics]({KEYWORD_PLANNER})", "",
                   "Use separate Dubai, Abu Dhabi and dual-hub campaigns. The PPC map proposes exact and phrase variants for commercial "
                   "and transactional terms. Informational entries stay in research. Review search terms for consumer bookings and jobs before "
                   "applying exclusions. Review job, salary, internship and consumer reservation queries for negative matching. "
                   "Use cross-market negatives only when the query explicitly names the other emirate. "
                   "Track qualified proposal enquiries by canonical landing page.", ""])
    write(ROOT / "docs/KOONAFA_UAE_GSA_DUAL_HUB_SEO_MATRIX.md", "\n".join(matrix))

    with (ROOT / "docs/KOONAFA_UAE_GSA_DUAL_HUB_PPC_MAP.csv").open("w", newline="") as output:
        csv_writer = csv.writer(output, lineterminator="\n")
        csv_writer.writerow(["Page #", "Campaign", "Ad Group", "Intent", "Exact", "Phrase", "Variants",
                             "Final URL", "Brief volume (unverified)", "Verified avg. monthly searches", "Status"])
        for row in rows:
            research = row["intent"] == "Informational"
            market = MARKETS[row["market"]] if row["market"] != "guides-comparisons" else "Dual-hub"
            keyword = row["keyword"]
            csv_writer.writerow([row["id"], f"UAE GSA | {market}", keyword, row["intent"],
                                 "" if research else f"[{keyword}]", "" if research else f'"{keyword}"',
                                 row["aliases"], BASE + row["path"], row["brief_volume"], "",
                                 "Research only" if research else "Planner validation pending"])

    with (ROOT / "docs/KOONAFA_UAE_GSA_DUAL_HUB_GKP_SEEDS.csv").open("w", newline="") as output:
        seed_writer = csv.writer(output, lineterminator="\n")
        seed_writer.writerow(["Keyword"])
        for row in rows:
            for keyword in (row["keyword"], *row["aliases"].split(";")):
                if keyword.strip():
                    seed_writer.writerow([keyword.strip()])


if __name__ == "__main__":
    rows = load_rows()
    build_pages(rows)
    write_planning_files(rows)
