#!/usr/bin/env python3
"""Generate India's trade representation pages, keyword architecture and paid search map."""
import csv
from dataclasses import dataclass
import re

from build_india import HOST, ROOT
from build_india_dmc import Page as IndiaPage, link, render

BASE = "/india/trade-representation/"
LABEL = "Trade Representation"
TRADE_ROOT = "/india/tourism-and-trade-support"
GROUPS = (
    ("Mandates and market readiness", "Principal", {1, 2, 3, 4, 18, 19, 24, 56, 73, 75, 76, 77, 78, 79, 80, 81, 86, 89, 93, 94, 95, 96, 97, 98, 99, 100}),
    ("Tourism boards and trade events", "Principal", {5, 6, 33, 34, 57, 58, 59, 60, 61, 62, 70, 88}),
    ("Hotel and wholesale distribution", "Trade", {7, 8, 14, 17, 21, 25, 26, 27, 28, 49, 52, 63, 64, 69, 82, 90, 91, 92}),
    ("Attractions and activities", "Trade", {11, 12, 29, 30, 31, 32, 50, 71}),
    ("Transport and fleet buyers", "Trade", {15, 22, 35, 36, 37}),
    ("Corporate travel and MICE", "Trade", {16, 20, 38, 39, 40, 72, 87}),
    ("DMCs and tour operators", "Trade", {9, 10, 41, 42, 43, 44, 51, 53, 54, 55, 74, 84, 85}),
    ("Airline and ticketing partners", "Trade", {13, 45, 46, 68}),
    ("Agency and platform partners", "Trade", {23, 47, 48, 65, 66, 67, 83}),
)
EXISTING = {
    1: "/india/tourism-and-trade-support-in-india",
    2: "/GSA",
    3: TRADE_ROOT + "/market-guides/travel-trade-representation-in-mumbai/",
    4: "/india/tourism-board-representation-delhi/",
    5: "/gsa/tourism-board-representation-india.html",
    6: "/india/tourism-board-representation-delhi/",
    7: "/gsa/hotel-representation-india.html",
    9: "/gsa/dmc-representation-india.html",
    10: "/gsa/dmc-representation-india.html",
    11: TRADE_ROOT + "/contracting-and-sales/attraction-and-theme-park-representation-india/",
    12: "/gsa/attraction-ticket-distributor-india.html",
    13: "/global/representation/airline-rail-and-transit-rep/airline-gsa-representation-company-in-india/",
    14: "/gsa/bedbank-representation-india.html",
    15: "/gsa/car-rental-gsa-india.html",
    16: "/gsa/tmc-representation-india.html",
    17: "/india/dmc/hotel-contracting-company-in-india/",
    18: TRADE_ROOT + "/contracting-and-sales/regional-travel-trade-sales-representation/",
    19: "/gsa/destination-marketing-agency-india.html",
    20: "/gsa/mice-representation-india.html",
    21: "/gsa/luxury-hotel-gsa-india.html",
    22: "/gsa/cruise-gsa-india.html",
    23: "/gsa/travel-technology-representation-india.html",
    24: "/GSA",
    30: "/gsa/theme-park-passes-india.html",
    35: "/india/dmc/tourist-transport-operator-in-india/",
    41: "/india/dmc/tour-operators-in-india/",
    51: "/gsa/dmc-representation-india.html",
    52: "/india/guides/india-outbound-market-entry/",
    56: "/gsa/middle-east-dmc-representation-india.html",
    57: TRADE_ROOT + "/market-guides/satte-otm-and-ttf-trade-support/",
    58: TRADE_ROOT + "/market-guides/satte-otm-and-ttf-trade-support/",
    59: TRADE_ROOT + "/contracting-and-sales/travel-trade-roadshow-planning-in-india/",
    61: TRADE_ROOT + "/contracting-and-sales/b2b-travel-fam-trip-management-in-india/",
    80: TRADE_ROOT + "/contracting-and-sales/regional-travel-trade-sales-representation/",
    77: "/case-studies",
    83: "/india/dmc/how-to-start-a-travel-agency-in-india/",
    89: TRADE_ROOT + "/travel-operations/travel-trade-databases-and-directories-in-india/",
    100: "/global#contact",
}
SOURCES = {
    33: ("https://tourism.gov.in/", "India Ministry of Tourism"),
    46: ("https://www.iata.org/en/services/travel-agency-program/travel-agent-resources/", "IATA travel agent resources"),
    68: ("https://www.iata.org/en/services/travel-agency-program/travel-agent-resources/", "IATA travel agent resources"),
    75: ("https://tourism.gov.in/market-research-and-statistics", "India Ministry of Tourism statistics and reports"),
}
CAPS = {"b2b", "gsa", "dmc", "tmc", "mice", "iata", "bsp", "xml", "api", "nto", "roi", "fit", "satte", "ttf", "fam", "gcc", "uae", "rfq", "uhnw"}
SHORT_TITLES = {
    29: "B2B Tours, Attractions and Activities in India",
    36: "Luxury Chauffeur and Coach Contracting India",
    46: "IATA Air Ticketing Consolidators in Mumbai and Delhi",
    48: "India Multi-City Agency Territory Comparison",
    63: "India Outbound Hotel Rate Benchmark Worksheet",
    64: "International Hotel Contracting for the Indian Market",
    73: "GSA vs. Direct Branch Office in India",
    81: "What Is a GSA in India Travel and Tourism?",
    82: "What Does an India Hotel Representation Company Do?",
    84: "How to Start a Tour Operator Business in India",
    87: "MICE and Offsite Venues for Indian Companies",
    92: "Vegetarian and Jain Catering for Global Hotels",
    97: "India Tourism Representation Proposal Template",
    98: "ROI Calculator for India GSA Representation",
}
CAMPAIGNS = (
    ("Principal mandates", "1200–3800", "India and confirmed international principal markets, split by location", {1, 5, 7, 9, 13, 16, 19, 20, 24, 53, 54, 55}),
    ("Wholesale & bedbank", "900–2800", "Mumbai, Delhi, Bengaluru and verified supplier markets", {14, 17, 25, 26, 27, 28, 49, 64, 91}),
    ("Attractions & transport", "700–2200", "Selected India metros and approved supplier markets", {11, 12, 15, 29, 30, 31, 36, 50}),
    ("TMC & ticketing", "850–2600", "Mumbai, Delhi, Bengaluru, Hyderabad and Chennai", {38, 39, 40, 42, 43, 44, 46, 68, 72}),
)
PAID_EXISTING = {1, 5, 7, 9, 11, 12, 13, 14, 15, 16, 17, 19, 20, 24, 30}


@dataclass(frozen=True)
class Page(IndiaPage):
    @property
    def path(self):
        if self.number == 1:
            return BASE
        slug = re.sub(r"[^a-z0-9]+", "-", self.keyword.casefold()).strip("-")
        return f"{BASE}{slug}/"


def load():
    with (ROOT / "config/india-trade-keyword-reference.csv").open() as file:
        refs = {int(row["id"]): row for row in csv.DictReader(file)}
    groups = {i: (group, track) for group, track, ids in GROUPS for i in ids}
    assert sum(len(ids) for _, _, ids in GROUPS) == len(groups) == len(refs) == 100
    pages = []
    for line in (ROOT / "config/india-trade-editorial.txt").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        raw, override, subtitle, guidance, check = (part.strip() for part in line.split("|"))
        number = int(raw)
        ref = refs[number]
        keyword = override or ref["keyword"]
        title = SHORT_TITLES.get(number) or " ".join(word.upper() if word in CAPS else word.title() for word in keyword.split())
        intent = ref["intent"].replace("-Info", "")
        if number in {25, 29, 35, 38, 42, 43, 44, 45, 46, 47, 53, 54, 55, 72, 73, 98}:
            intent = "Commercial"
        if override and number not in {1, 9, 14, 16, 24, 100} and intent == "Transactional":
            intent = "Commercial"
        if number in {65, 66, 67, 75, 77, 89, 95, 99}:
            intent = "Informational"
        group, track = groups[number]
        fmt = "Pillar & Directory" if number == 1 else "Comparison" if number in {35, 38, 46, 48, 73, 74} else "Guide"
        if "checklist" in keyword:
            fmt = "Checklist"
        if number in {97, 98, 100}:
            fmt = {97: "Proposal Template", 98: "Calculator", 100: "Enquiry Page"}[number]
        pages.append(Page(number, keyword, title, subtitle, guidance, check, intent,
                          "" if override else ref["brief_volume"], fmt, group, track))
    for attr in ("number", "path", "keyword", "title", "subtitle", "approach", "check"):
        assert len({getattr(page, attr) for page in pages}) == len(pages) == 100, attr
    for page in pages:
        assert 0 < len(page.title) < 60 and 0 < len(page.subtitle.split()) < 12, (page.number, page.title, page.subtitle)
    assert all(refs[i]["keyword"] not in {p.keyword for p in pages} for i in EXISTING)
    return sorted(pages, key=lambda p: (p.intent == "Informational", -int(p.volume or "-1"),
                                        p.intent != "Transactional", p.number)), refs


def extras(page, by_id):
    if page.number == 1:
        return '<h2>Explore regional coverage</h2><ul>' + "".join(
            f"<li>{link(by_id[i].path, name)}</li>" for i, name in
            ((3, "Mumbai and West India"), (4, "Delhi and North India"),
             (28, "Bengaluru and South India"), (80, "Multi-region coverage"))) + (
                 f"<li>{link(TRADE_ROOT + '/market-guides/travel-trade-consultancy-in-kolkata-and-east-india/', 'Kolkata and East India')}</li></ul>")
    if page.number == 97:
        fields = ("Principal and territory", "Products and exclusions", "Named accounts and quote authority",
                  "Fees and commission basis", "Approvals and market calendar",
                  "Reporting and milestones", "Renewal and exit responsibilities")
        return "<h2>Copyable proposal fields</h2><ul>" + "".join(f"<li>{field}</li>" for field in fields) + "</ul>"
    if page.number == 98:
        return f'''<h2>Calculate expected contribution and ROI</h2>
<form id="trade-roi">
<p><label>Qualified opportunities <input name="opportunities" type="number" min="0" step="1" required></label></p>
<p><label>Expected conversion (%) <input name="conversion" type="number" min="0" max="100" step="any" required></label></p>
<p><label>Expected cancellation (%) <input name="cancellation" type="number" min="0" max="100" step="any" required></label></p>
<p><label>Net contribution per booking (INR) <input name="margin" type="number" step="any" required></label></p>
<p><label>Total retainer and campaign costs (INR) <input name="costs" type="number" min="0" step="any" required></label></p>
<button class="btn btn-soft" type="submit">Calculate contribution</button>
<p><output aria-live="polite"></output></p>
</form>
<p>Use one period for all inputs. Change the assumptions to compare conservative and strong scenarios.</p>
<script src="{BASE}roi.js" defer></script>'''
    return ""


def write_maps(pages, refs):
    docs = ROOT / "docs"
    lines = ["# India travel trade representation SEO map", "",
             "Reported search figures are estimates transcribed from the supplied brief. "
             "Keyword Planner location, language, network and reporting dates are unavailable. "
             "New intent replacements carry no inherited volume.", "",
             "| Page # | Primary Target Keyword | Monthly Search Volume | Search Intent | SEO Title Tag (<60 chars) | Conversion Tagline (Hero Subtitle) | Page Format |",
             "| ---: | --- | ---: | --- | --- | --- | --- |"]
    for i, p in enumerate(pages, 1):
        volume = f"{int(p.volume):,} (est.)" if p.volume else "Unverified"
        lines.append(f"| {i} | {p.keyword} | {volume} | {p.intent} | {p.title} | {p.subtitle} | [{p.format}]({HOST + p.path}) |")
    lines.extend(["", "## Existing owners and query consolidation", "",
                  "| Query from the brief | Owner |", "| --- | --- |"])
    for n, path in sorted(EXISTING.items()):
        lines.append(f"| {refs[n]['keyword']} | [Existing owner]({HOST + path}) |")
    lines.extend(["", "The new pages focus on particular commercial or operational decisions. Generic near-duplicates "
                  "such as city-only wholesaler variants were replaced with specific contracting workflows. Broad retail, "
                  "tax and financial-regulation terms were excluded from the new acquisition plan. Review Search Console "
                  "query-to-URL data once Google crawls the pages.", "",
                  "## Google Ads mapping", "",
                  "The accompanying CSV includes suggested exact keywords, phrase tests and a controlled geography. "
                  "INR bid bands are illustrative campaign estimates from the brief. The verified historical and auction "
                  "columns are intentionally blank. Export Google Ads Keyword Planner metrics separately by target market. "
                  "Keep campaigns on hold pending service scope, URL and metric verification. Track qualified trade briefs "
                  "as the primary conversion and WhatsApp clicks separately.", ""])
    (docs / "INDIA_TRADE_100_SEO_PAGES.md").write_text("\n".join(lines))
    with (docs / "INDIA_TRADE_PPC_MAP.csv").open("w", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["Page", "Landing ownership", "Keyword", "Intent", "Brief monthly estimate",
                         "Verified Planner volume", "Verified competition", "Verified bid low INR", "Verified bid high INR",
                         "Campaign", "Exact", "Phrase test", "Illustrative campaign bid band INR", "Geo",
                         "Suggested negatives", "Landing URL", "Primary conversion", "Status"])
        for i, page in enumerate(pages, 1):
            write_ppc_row(writer, i, page.number, page.keyword, page.intent, page.volume, page.path, "New")
        for n in sorted(PAID_EXISTING):
            ref = refs[n]
            write_ppc_row(writer, "", n, ref["keyword"], ref["intent"], ref["brief_volume"], EXISTING[n], "Existing")


def write_ppc_row(writer, index, n, keyword, intent, volume, path, owner):
    match = next(((name, band, geo) for name, band, geo, ids in CAMPAIGNS if n in ids and intent != "Informational"), None)
    campaign, band, geo = match or ("", "", "")
    negatives = "jobs; salary; recruitment; internship; cheap flights; holiday package; visa status; free"
    writer.writerow([index, owner, keyword, intent, volume, "", "", "", "", campaign,
                     f"[{keyword}]" if match else "", f'"{keyword}"' if match else "", band, geo,
                     negatives if match else "", HOST + path, "Qualified trade brief" if match else "",
                     "Hold pending service and Planner verification" if match else "Organic only"])


def main():
    pages, refs = load()
    by_id = {p.number: p for p in pages}
    for page in pages:
        target = ROOT / page.path.lstrip("/") / "index.html"
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(render(page, pages, base=BASE, label=LABEL, groups=GROUPS, sources_by_id=SOURCES,
                                 existing=EXISTING, extra=extras(page, by_id),
                                 directory_labels={"Principal": "For principals", "Trade": "For trade buyers"},
                                 generator="build_india_trade_representation.py"))
    sitemap = "sitemap-india-trade-representation.xml"
    urls = [f"  <url><loc>{HOST + page.path}</loc></url>" for page in pages]
    (ROOT / sitemap).write_text("\n".join(['<?xml version="1.0" encoding="UTF-8"?>',
         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">', *urls, "</urlset>", ""]))
    index = ROOT / "sitemap-index.xml"
    current = index.read_text()
    if f"/{sitemap}</loc>" not in current:
        index.write_text(current.replace("</sitemapindex>",
                          f"  <sitemap><loc>{HOST}/{sitemap}</loc></sitemap>\n</sitemapindex>"))
    write_maps(pages, refs)
    print(f"Generated {len(pages)} India trade representation pages.")


if __name__ == "__main__":
    main()
