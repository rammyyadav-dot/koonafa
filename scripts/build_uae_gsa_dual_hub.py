"""Build Dubai and Abu Dhabi GSA content, canonical directory and keyword maps."""
import csv
import json
import re
from html import escape, unescape
from urllib.parse import quote

from apply_dubai_gsa_images import apply_dubai_images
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
DUBAI_FAQ = [
    ("Can a GSA support UAE distribution without a local subsidiary?",
     "A representation agreement can delegate specified commercial activity. The appropriate entity, approvals and authority depend on the activity and carrier arrangements. Confirm them with the relevant parties before agreeing to a launch date."),
    ("Does a GSA appointment include IATA BSP access?",
     "BSP participation and ticketing authority depend on the carrier and authorised entities. Ask the proposed representative to document exactly who issues, refunds and settles tickets."),
]
DUBAI_MANDATE = """
<h3>Sales coverage and commercial authority</h3>
<p>Passenger sales may include agency account development, route education and corporate introductions. Cargo sales requires its own lane, capacity and forwarder brief. Ask the carrier to approve which rates, booking functions and settlement activities the representative may handle.</p>
<h3>Hotels, resorts and destination management</h3>
<p>Hotel and DMC principals can define an initial set of trade accounts, net terms, key booking windows and escalation contacts. Put a quote-ready package in front of buyers before committing to roadshows or a wider campaign.</p>
<h3>Market entry, onboarding and reporting</h3>
<p>Begin with a market and pricing review. Test the first offer and servicing flow with a small group of agents. Set the reporting cadence around qualified enquiries, confirmed bookings and realised revenue.</p>
"""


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


def with_dubai_faq(document):
    def add_faq(match):
        graph = json.loads(match[1])
        entities = [entry for entry in graph["@graph"] if entry["@type"] != "FAQPage"]
        entities.append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": question, "acceptedAnswer": {"@type": "Answer", "text": answer}}
            for question, answer in DUBAI_FAQ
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
    detail = ""
    if row["id"] == "1":
        detail = DUBAI_MANDATE + "".join(f"<h3>{escape(question)}</h3><p>{escape(answer)}</p>"
                                       for question, answer in DUBAI_FAQ)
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
    if row["id"] == "1":
        document = with_dubai_faq(document)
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
        write(target, render(row["title"], row["tagline"], row["path"], row["answer"], content, ("#contact", contact_label)))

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
    apply_dubai_images(rows)
    write_planning_files(rows)
