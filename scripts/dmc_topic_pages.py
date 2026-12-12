"""Publish keyword-mapped pages beneath an existing DMC destination hub."""
import csv
import json
import re
from collections import defaultdict
from dataclasses import dataclass
from html import escape

from build_dmc_destinations import HOST, ROOT, hero, replace_hero, render, update_block, write
from build_uae_gsa import link, links

SCHEMA = re.compile(r'(<script type="application/ld\+json">)(.*?)(</script>)', re.S)


def update_metadata(document, row):
    title = escape(row["seo_title"], quote=True)
    description = escape(row["tagline"], quote=True)
    document = re.sub(r"<title>[^<]*</title>", lambda _: f"<title>{title}</title>", document, count=1)
    for tag in ('name="description"', 'property="og:description"'):
        document = re.sub(r'(' + tag + r' content=")[^"]*"', lambda m: m[1] + description + '"', document, count=1)
    for tag in ('property="og:title"', 'name="twitter:title"'):
        document = re.sub(r'(' + tag + r' content=")[^"]*"', lambda m: m[1] + title + '"', document, count=1)
    return document


def add_brief_field(content):
    if 'name="brief"' in content:
        return content
    return content.replace('<button type="button" data-dmc-next',
                           '<label>Brief details<input name="brief" maxlength="350" '
                           'placeholder="Dates, route, services or India sales objectives"></label>'
                           '<button type="button" data-dmc-next', 1)


@dataclass(frozen=True)
class DestinationTopicPages:
    slug: str
    market: str
    supplier: str
    example: str
    section_labels: tuple[str, ...]
    representation: frozenset[int]
    sources: dict[int, tuple[tuple[str, str], ...]]
    existing_topics: frozenset[str] = frozenset()
    new_hub: bool = False
    core_schema_last: int = 15

    @property
    def hub(self):
        return f"/global/representation/dmc-destinations/{self.slug}/"

    @property
    def label(self):
        return f"{self.market} DMC in India"

    def section_links(self, group, skip=None):
        priority = {"Transactional": 0, "Commercial": 1, "Navigational": 2, "Informational": 3}
        return [(row["h1"], row["path"]) for row in sorted(group, key=lambda row: priority[row["intent"]])
                if row["path"] not in {self.hub, skip}]

    def directory(self, groups, pillar):
        sections = []
        for label, group in zip(self.section_labels, groups.values(), strict=True):
            sections.append(f'<section class="dmc-directory"><h3>{label}</h3>{links(self.section_links(group))}</section>')
        return (f'<div class="wrap directory" id="{self.slug}-trade-guides"><h2>{self.market} trade guides</h2>'
                f'<p>{escape(pillar["brief"])}</p><p>{escape(pillar["checkpoint"])}</p>'
                + "".join(sections) + "</div>")

    def add_schema(self, document, row):
        number = int(row["id"])
        url = HOST + row["path"]

        def enrich(match):
            data = json.loads(match[2])
            graph = data["@graph"]
            graph[0].update(name=row["h1"], description=row["tagline"])
            crumbs = graph[1]["itemListElement"]
            if number > 1:
                crumbs.insert(-1, {"@type": "ListItem", "name": self.label, "item": HOST + self.hub})
            for position, crumb in enumerate(crumbs, 1):
                crumb["position"] = position
            crumbs[-1]["name"] = row["h1"]
            if number <= self.core_schema_last:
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

    def quote_form(self, row):
        content = hero(row["h1"], row["tagline"], row["primary_keyword"], partner=int(row["id"]) in self.representation)
        return (add_brief_field(content).replace('placeholder="e.g. Thailand"', f'placeholder="e.g. {self.example}"')
                .replace("Get Net B2B Tariff / Proposal ↗", "Request a B2B Proposal ↗")
                .replace("Overseas DMC seeking India representation</label>",
                         f"{self.supplier} supplier seeking India representation</label>"))

    def topic_content(self, row, group):
        number = int(row["id"])
        source = "".join(f"<p>{link(*resource)}</p>" for resource in self.sources.get(number, ()))
        peers = self.section_links(group, skip=row["path"])
        related = f"""<aside class="related" aria-labelledby="{self.slug}-related"><h2 id="{self.slug}-related">Related {self.market} resources</h2>
{links(peers)}</aside>""" if peers else ""
        return f"""<div class="wrap content"><article>
<h2>{"Sample day-by-day itinerary" if number >= 98 else "What to plan"}</h2>
<p>{escape(row["brief"])}</p>{source}
<details><summary>What should I verify before confirming?</summary><p>{escape(row["checkpoint"])}</p></details>
<p>Explore the {link(self.label, self.hub)} trade desk.</p></article>
{related}</div>"""
    def topic_page(self, row, group):
        document = render(row["h1"], row["tagline"], row["tagline"], row["path"],
                          self.topic_content(row, group))
        document = document.replace('<li aria-current="page">', f'<li>{link(self.label, self.hub)}</li><li aria-current="page">', 1)
        return self.add_schema(update_metadata(replace_hero(document, self.quote_form(row)), row), row)

    def publish(self):
        with (ROOT / f"config/{self.slug}-keyword-map.tsv").open(encoding="utf-8", newline="") as file:
            rows = list(csv.DictReader(file, delimiter="\t"))
        assert [int(row["id"]) for row in rows] == list(range(1, 101))
        for field in ("primary_keyword", "path", "seo_title", "h1", "tagline"):
            assert len({row[field].casefold() for row in rows}) == len(rows), field
        assert rows[0]["path"] == self.hub
        assert all((row["path"].startswith(self.hub) or row["path"] in self.existing_topics)
                   and len(row["seo_title"]) < 60 and len(row["h1"].split()) < 12 for row in rows)

        groups = defaultdict(list)
        for row in rows:
            groups[row["cluster"]].append(row)
        for row in rows[1:]:
            route = row["path"]
            path = ROOT / route.strip("/") / "index.html"
            group = groups[row["cluster"]]
            if route in self.existing_topics:
                document = add_brief_field(update_metadata(path.read_text(encoding="utf-8"), row))
                write(path, update_block(document, f"{self.slug.upper()} EXISTING TOPIC",
                                         self.topic_content(row, group), "</main>"))
            else:
                write(path, self.topic_page(row, group))

        pillar = ROOT / self.hub.strip("/") / "index.html"
        if self.new_hub:
            hub_row = rows[0]
            document = render(hub_row["h1"], hub_row["tagline"], hub_row["tagline"], self.hub, "")
            document = replace_hero(document, self.quote_form(hub_row))
        else:
            document = pillar.read_text(encoding="utf-8")
        document = update_metadata(document, rows[0])
        document = re.sub(r'(<p class="dmc-convert-subtitle">)[^<]*', lambda m: m[1] + escape(rows[0]["tagline"]), document, count=1)
        document = document.replace('placeholder="e.g. Thailand"', f'placeholder="e.g. {self.example}"')
        document = add_brief_field(document)
        document = update_block(document, f"{self.slug.upper()} DIRECTORY JUMP",
                                f'<p>{link(f"Browse {self.market} trade guides", f"#{self.slug}-trade-guides")}</p>',
                                '<ul class="dmc-convert-pills"')
        document = update_block(document, f"{self.slug.upper()} TOPIC DIRECTORY", self.directory(groups, rows[0]), "</main>")
        write(pillar, self.add_schema(document, rows[0]))

        sitemap = ROOT / "sitemap-dmc-destinations.xml"
        indexed = rows if self.new_hub else rows[1:]
        entries = "\n".join(f'  <url><loc>{HOST}{row["path"]}</loc></url>'
                            for row in indexed if row["path"] not in self.existing_topics)
        write(sitemap, update_block(sitemap.read_text(encoding="utf-8"), f"{self.slug.upper()} TOPIC PAGES", entries, "</urlset>"))
