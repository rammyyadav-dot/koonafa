"""Extend the existing Turkey DMC pillar with keyword-mapped topic pages."""
import csv
import json
import re
from collections import defaultdict
from html import escape

from build_dmc_destinations import HOST, ROOT, hero, replace_hero, render, update_block, write
from build_uae_gsa import link, links

HUB = "/global/representation/dmc-destinations/turkey/"
LABEL = "Turkey DMC in India"
SCHEMA = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)
SECTION_LABELS = (
    "Trade sourcing and B2B packages", "Turkey MICE and corporate events", "Türkiye destinations",
    "Transport, hotels and ground services", "Multi-country routes",
    "Specialist groups and experiences", "India travel trade markets", "Planning and compliance guides",
    "Destination and supplier comparisons", "India sales representation", "Multi-day itinerary proposals",
)
REPRESENTATION = {3, 7, 93, 94, 96, 97}
VISA_SOURCE = "https://www.mfa.gov.tr/visa-information-for-foreigners.en.mfa"


def section_links(group, skip=None):
    priority = {"Transactional": 0, "Commercial": 1, "Navigational": 2, "Informational": 3}
    return [(row["h1"], row["path"]) for row in sorted(group, key=lambda row: priority[row["intent"]])
            if row["path"] not in {HUB, skip}]


def directory(groups, pillar):
    sections = []
    for label, group in zip(SECTION_LABELS, groups.values(), strict=True):
        sections.append(f'<section class="dmc-directory"><h3>{label}</h3>{links(section_links(group))}</section>')
    return ('<div class="wrap directory" id="turkey-trade-guides"><h2>Turkey trade guides</h2>'
            f'<p>{escape(pillar["brief"])}</p><p>{escape(pillar["checkpoint"])}</p>'
            + "".join(sections) + "</div>")


def update_metadata(document, row):
    title = escape(row["seo_title"], quote=True)
    description = escape(row["tagline"], quote=True)
    document = re.sub(r"<title>[^<]*</title>", lambda _: f"<title>{title}</title>", document, count=1)
    for tag in ('name="description"', 'property="og:description"'):
        document = re.sub(r'(' + tag + r' content=")[^"]*"', lambda m: m[1] + description + '"', document, count=1)
    for tag in ('property="og:title"', 'name="twitter:title"'):
        document = re.sub(r'(' + tag + r' content=")[^"]*"', lambda m: m[1] + title + '"', document, count=1)
    return document


def add_schema(document, row):
    number = int(row["id"])
    url = HOST + row["path"]

    def enrich(match):
        data = json.loads(match[2])
        graph = data["@graph"]
        graph[0].update(name=row["h1"], description=row["tagline"])
        crumbs = graph[1]["itemListElement"]
        if number > 1:
            crumbs.insert(-1, {"@type": "ListItem", "name": LABEL, "item": HOST + HUB})
        for position, crumb in enumerate(crumbs, 1):
            crumb["position"] = position
        crumbs[-1]["name"] = row["h1"]
        if number <= 15:
            graph[:] = [node for node in graph if node.get("@id") != HOST + "/#organization"]
            graph.append({"@type": ["Organization", "TravelAgency"], "@id": HOST + "/#organization",
                          "name": "Koonafa Global", "url": HOST + "/", "email": "Hello@koonafa.com"})
        if 76 <= number <= 92:
            graph.append({"@type": "FAQPage", "mainEntity": [{"@type": "Question",
                          "name": "What should I verify before confirming?",
                          "acceptedAnswer": {"@type": "Answer", "text": row["checkpoint"]}}]})
        if number >= 98:
            graph.append({"@type": "TouristTrip", "name": row["h1"], "url": url, "description": row["brief"],
                          "offers": {"@type": "Offer", "url": url + "#fast-track",
                                     "description": "Custom agency proposal with rates and availability by travel date."}})
        if number == 1:
            graph[0]["@type"] = "CollectionPage"
        return match[1] + json.dumps(data, ensure_ascii=False).replace("<", chr(92) + "u003c") + match[3]

    return SCHEMA.sub(enrich, document, count=1)


def add_brief_field(content):
    if 'name="brief"' in content:
        return content
    return content.replace('<button type="button" data-dmc-next',
                           '<label>Brief details<input name="brief" maxlength="350" '
                           'placeholder="Dates, route, services or India sales objectives"></label>'
                           '<button type="button" data-dmc-next', 1)


def quote_form(row):
    content = hero(row["h1"], row["tagline"], row["primary_keyword"], partner=int(row["id"]) in REPRESENTATION)
    return (add_brief_field(content).replace('placeholder="e.g. Thailand"', 'placeholder="e.g. Istanbul and Cappadocia"')
            .replace("Get Net B2B Tariff / Proposal ↗", "Request a B2B Proposal ↗")
            .replace("Overseas DMC seeking India representation</label>",
                     "Turkish supplier seeking India representation</label>"))


def topic_page(row, group):
    number = int(row["id"])
    source = f'<p>{link("Türkiye Ministry of Foreign Affairs visa guidance", VISA_SOURCE)}</p>' if number == 76 else ""
    body = f"""<div class="wrap content"><article>
<h2>{"Sample day-by-day itinerary" if number >= 98 else "What to plan"}</h2>
<p>{escape(row["brief"])}</p>{source}
<details><summary>What should I verify before confirming?</summary><p>{escape(row["checkpoint"])}</p></details>
<p>Explore the {link(LABEL, HUB)} trade desk.</p></article>
<aside class="related" aria-labelledby="turkey-related"><h2 id="turkey-related">Related Turkey resources</h2>
{links(section_links(group, skip=row["path"]))}</aside></div>"""
    document = render(row["h1"], row["tagline"], row["tagline"], row["path"], body)
    document = document.replace('<li aria-current="page">', f'<li>{link(LABEL, HUB)}</li><li aria-current="page">', 1)
    return add_schema(update_metadata(replace_hero(document, quote_form(row)), row), row)


def publish():
    with (ROOT / "config/turkey-keyword-map.tsv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file, delimiter="\t"))
    assert [int(row["id"]) for row in rows] == list(range(1, 101))
    for field in ("primary_keyword", "path", "seo_title", "h1", "tagline"):
        assert len({row[field].casefold() for row in rows}) == len(rows), field
    assert all(row["path"].startswith(HUB) and len(row["seo_title"]) < 60 and len(row["h1"].split()) < 12 for row in rows)

    groups = defaultdict(list)
    for row in rows:
        groups[row["cluster"]].append(row)
    for row in rows[1:]:
        write(ROOT / row["path"].strip("/") / "index.html", topic_page(row, groups[row["cluster"]]))

    pillar = ROOT / HUB.strip("/") / "index.html"
    document = update_metadata(pillar.read_text(encoding="utf-8"), rows[0])
    document = re.sub(r'(<p class="dmc-convert-subtitle">)[^<]*', lambda m: m[1] + escape(rows[0]["tagline"]), document, count=1)
    document = document.replace('placeholder="e.g. Thailand"', 'placeholder="e.g. Istanbul and Cappadocia"')
    document = add_brief_field(document)
    document = update_block(document, "TURKEY DIRECTORY JUMP",
                            f'<p>{link("Browse Turkey trade guides", "#turkey-trade-guides")}</p>',
                            '<ul class="dmc-convert-pills"')
    document = update_block(document, "TURKEY TOPIC DIRECTORY", directory(groups, rows[0]), "</main>")
    write(pillar, add_schema(document, rows[0]))

    sitemap = ROOT / "sitemap-dmc-destinations.xml"
    entries = "\n".join(f'  <url><loc>{HOST}{row["path"]}</loc></url>' for row in rows[1:])
    write(sitemap, update_block(sitemap.read_text(encoding="utf-8"), "TURKEY TOPIC PAGES", entries, "</urlset>"))


if __name__ == "__main__":
    publish()
