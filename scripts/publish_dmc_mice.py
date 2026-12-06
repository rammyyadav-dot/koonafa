"""Publish the approved DMC and MICE buyer content on canonical routes."""
import json
import re
from collections import defaultdict
from html import escape
from urllib.parse import quote

from build_dmc_destinations import HOST, HUB, ROOT, link, links, render, update_block, write

MICE = "/india/dmc/mice-dmc-in-india/"
ROWS = json.loads((ROOT / "config/dmc-mice-seo.json").read_text(encoding="utf-8"))
MARKER = "DMC MICE BUYER CONTENT"


def route_file(path):
    return ROOT / (path.strip("/") + ("/index.html" if path.endswith("/") else ".html"))


def sentence(text):
    return text if text.endswith((".", "!", "?")) else text + "."


def body(row, *, new):
    heading = "Plan your programme" if new else row["tagline"]
    check_heading = "Apply the checklist" if row["intent"] == "Informational" else "What to confirm before committing"
    url = "https://wa.me/919172712982?text=" + quote(
        "Hello Koonafa, I would like to discuss " + row["head"] + ". "
        "Company: [company] · Dates: [dates] · Group size: [headcount] · Scope: [details]"
    )
    action = "" if row["intent"] == "Informational" else (
        f'<p><a class="button" href="{escape(url, quote=True)}">{escape(row["cta"])}</a></p>'
    )
    related = [(r["head"], r["path"]) for r in ROWS if r["segment"] == row["segment"] and r["path"] != row["path"]][:3]
    parent = ("India corporate events and MICE", MICE) if "MICE" in row["segment"] else ("India DMC Rep directory", HUB)
    if parent[1] != row["path"] and parent not in related:
        related.insert(0, parent)
    special = ""
    if row["path"] == MICE:
        special = """
<h3>Match the partner to the event</h3>
<p>For a Delhi conference, compare hotel-to-venue transfers with loading access and breakout room layouts. For a Goa incentive, check whether the planned signature experience can take the full group and ask for a weather alternative. For a multi-city programme, identify who owns each handover.</p>
<h3>Compare itemised RFPs</h3>
<p>Give bidders the same room block by night, delegate count, event agenda, arrival estimates, accessibility and dietary requirements. Compare unit rates, taxes, availability, overtime, option expiry and cancellation terms. Request references from comparable events and confirm who can approve changes on-site.</p>
<h3>Confirm the contracting scope</h3>
<p>Confirm the contracting party, delivery team and supplier responsibilities in writing before making a deposit. Overseas venues and DMCs seeking Indian buyers can contact our <a href="/gsa/mice-representation-india">MICE representation desk</a>.</p>
<p><a href="https://icpb.in/destinations">India Convention Promotion Bureau venue directory</a></p>"""
    return f"""<section id="planning" class="dmc-existing-brief" aria-label="{escape(row['head'], quote=True)} planning">
<div class="wrap">
<h2>{escape(heading)}</h2>
<p>{escape(sentence(row['approach']))}</p>
<h3>{check_heading}</h3>
<p>{escape(sentence(row['check']))}</p>
{special}
{action}
<nav aria-label="Related trade pages">{links(related)}</nav>
</div>
</section>"""


def update_titles(document, title):
    title = escape(title, quote=True)
    document, count = re.subn(r"<title>.*?</title>", lambda _: f"<title>{title}</title>", document, count=1, flags=re.S)
    if count != 1:
        raise ValueError("Page title missing")
    return re.sub(
        r'(<meta\s+(?:name|property)="(?:og|twitter):title"\s+content=")[^"]*(")',
        lambda m: m[1] + title + m[2], document,
    )


def build():
    assert len(ROWS) == len({r["path"] for r in ROWS}) == 100
    assert all(len(r["title"]) < 60 and len(r["tagline"].split()) < 12 for r in ROWS)
    groups = defaultdict(list)
    proposed = []
    for row in ROWS:
        path = row["path"]
        file = route_file(path)
        groups[row["segment"]].append((row["head"], path))
        if row["existing"]:
            doc = file.read_text(encoding="utf-8")
            doc = re.sub(
                r'(<p class="(?:dmc-convert-subtitle|hero-lead)">)[^<]*(</p>)',
                lambda m: m[1] + escape(row["tagline"]) + m[2], doc, count=1,
            )
            doc = update_block(doc, MARKER, body(row, new=False), "</main>")
        else:
            proposed.append(path)
            desc = sentence(row["approach"])
            if len(desc) > 155:
                desc = desc[:151].rsplit(" ", 1)[0] + "…"
            doc = render(row["head"], row["tagline"], desc, path, body(row, new=True))
            if row["intent"] == "Informational":
                doc = re.sub(
                    r'<a class="button" href="https://wa.me/[^"]+">Discuss your brief on WhatsApp</a>',
                    '<a class="button" href="#planning">Read the guide</a>', doc, count=1,
                )
        write(file, update_titles(doc, row["title"]))

    hub_file = route_file(HUB)
    hub = hub_file.read_text(encoding="utf-8")
    cards = "".join(f"<details><summary>{escape(name)}</summary>{links(items)}</details>" for name, items in groups.items())
    section = f'<section class="wrap directory" id="dmc-and-mice"><h2>DMC sourcing and corporate events</h2>{cards}</section>'
    hub = update_block(hub, "DMC MICE DIRECTORY", section, "</main>")
    write(hub_file, hub)
    sitemap = "sitemap-dmc-mice.xml"
    urls = "\n".join(f"  <url><loc>{HOST}{path}</loc></url>" for path in proposed)
    write(ROOT / sitemap, '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "\n</urlset>\n")
    index = ROOT / "sitemap-index.xml"
    write(index, update_block(index.read_text(encoding="utf-8"), "DMC MICE SITEMAP",
                              f"  <sitemap><loc>{HOST}/{sitemap}</loc></sitemap>", "</sitemapindex>"))


if __name__ == "__main__":
    build()
