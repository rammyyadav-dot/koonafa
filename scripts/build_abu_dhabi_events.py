"""Publish the Abu Dhabi events cluster, reusing an established F1 URL."""
import csv
from dataclasses import dataclass
from html import escape
import json
from pathlib import Path
import re
from urllib.parse import quote

CITY = "/global/UAE/abu-dhabi/"
HUB = CITY + "events/"
BASE = "https://www.koonafa.com"
F1_PAGE = "/global/UAE/dubai/services/sports-tourism/abu-dhabi-formula-1-vip-hospitality/"
SOURCES = {
    "adnec": ("ADNEC Centre Abu Dhabi", "https://www.adnec.ae/en/visit"),
    "adipec": ("ADIPEC organiser", "https://www.adipec.com/frequently-asked-questions"),
    "idex": ("IDEX organiser", "https://www.idexuae.ae/"),
    "adihex": ("ADIHEX organiser", "https://www.adihex.net/"),
    "wfes": ("World Future Energy Summit organiser", "https://www.worldfutureenergysummit.com/"),
    "business": ("Abu Dhabi Convention & Exhibition Bureau", "https://abudhabicb.ae/"),
    "visit": ("Experience Abu Dhabi events calendar", "https://visitabudhabi.ae/en/events"),
    "f1": ("Yas Marina Circuit authorised sellers", "https://www.yasmarinacircuit.com/en/web/abu-dhabi-grand-prix/authorized-onsellers"),
    "yas": ("Yas Island events", "https://www.yasisland.com/en/events"),
    "arena": ("Etihad Arena official listings", "https://www.etihadarena.ae/en/events"),
    "art": ("Abu Dhabi Art", "https://www.abudhabiart.ae/en/About"),
    "mefcc": ("Middle East Film & Comic Con", "https://www.mefcc.com/"),
    "louvre": ("Louvre Abu Dhabi", "https://www.louvreabudhabi.ae/"),
    "milken": ("Milken Institute events", "https://milkeninstitute.org/events"),
}
INTENTS = {"T": "Transactional", "C": "Commercial", "I": "Informational"}


@dataclass
class Topic:
    keyword: str
    title: str
    subtitle: str
    intent: str
    format: str
    decision: str
    verify: str
    brief: str
    variants: str
    source: str

    @property
    def route(self):
        if self.keyword == "events in abu dhabi":
            return HUB
        if self.keyword == "abu dhabi f1 client hospitality itinerary":
            return F1_PAGE
        return HUB + re.sub(r"[^a-z0-9]+", "-", self.keyword).strip("-") + "/"

    @property
    def track(self):
        return {
            "adnec":"Exhibitions & Delegations","adipec":"Exhibitions & Delegations",
            "adihex":"Exhibitions & Delegations","idex":"Exhibitions & Delegations","wfes":"Exhibitions & Delegations",
            "business":"Meetings & Group Operations","milken":"Meetings & Group Operations",
            "f1":"Sport & Live Hospitality","arena":"Sport & Live Hospitality","yas":"Sport & Live Hospitality",
        }.get(self.source, "Culture & Destination Programmes")


def read_topics(root):
    config = root / "config/abu-dhabi-event-topics.txt"
    topics = [Topic(*line.split("|")) for line in config.read_text().splitlines() if line and not line.startswith("#")]
    assert len(topics) == 100
    for field in ("keyword", "title", "subtitle", "route", "decision", "verify", "brief"):
        assert len({getattr(t, field).casefold() for t in topics}) == 100, field
    for t in topics:
        assert len(t.title) < 60 and len(t.subtitle.split()) < 12, (t.title, t.subtitle)
        assert t.source in SOURCES and t.intent in INTENTS
    return topics


def file_for(output, route):
    return output / route.lstrip("/") / "index.html"


def links(rows):
    return "".join(f'<li><a href="{t.route}">{escape(t.title)}</a></li>' for t in rows)


def section(t, related, directory=""):
    label, url = SOURCES[t.source]
    action = ("Ask about group travel" if t.intent == "I" else "Request a trade planning brief")
    email = "mailto:hello@koonafa.com?subject=" + quote(t.title)
    wa = "https://wa.me/919172712982?text=" + quote(f"Hello Koonafa, I would like to discuss {t.keyword}. My group size and proposed dates are: ")
    return f'''<div class="ad-event-shell">
<section class="ad-event-brief" aria-label="Group planning brief">
  <h2>Planning the group programme</h2><p>{escape(t.decision)}</p>
  <h2>What to confirm</h2><p>{escape(t.verify)}</p>
  <h2>What to include in your brief</h2><p>{escape(t.brief)}</p>
  <p><a href="{escape(url, quote=True)}">{escape(label)}</a></p>
  <div class="ad-event-actions"><a class="ad-event-button" href="{wa}">{action}</a><a href="{email}">Email the trade desk</a></div>
</section>
{directory or f'<section class="ad-event-related"><h2>Related Abu Dhabi planning guides</h2><ul>{links(related)}</ul></section>'}
</div>'''


def html_page(t, topics):
    canonical = BASE + t.route
    label = escape(t.title)
    desc = escape(t.decision, quote=True)
    related = [p for p in topics if p.track == t.track and p.route != t.route and p.route != HUB]
    related.sort(key=lambda p: abs(topics.index(p) - topics.index(t)))
    related_by_event = [p for p in related if p.keyword.split()[0] == t.keyword.split()[0] and p.keyword.split()[0] != "abu"]
    related = list({p.route:p for p in related_by_event[:2]+related[:3]}.values())[:4]
    directory = ""
    if t.route == HUB:
        directory = '<section class="ad-event-related" aria-labelledby="event-directory"><h2 id="event-directory">Abu Dhabi event planning directory</h2>' + "".join(
            f'<details class="ad-event-group" open><summary>{escape(track)}</summary><ul>{links([p for p in topics if p.track==track and p.route!=HUB])}</ul></details>'
            for track in dict.fromkeys(p.track for p in topics)
        ) + '</section>'
    schema = json.dumps({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":i,"name":name,"item":url} for i,(name,url) in enumerate(
            [("Abu Dhabi",BASE+CITY)] + ([("Abu Dhabi events",BASE+HUB)] if t.route!=HUB else []) + [(t.title,canonical)],1)]})
    return f'''<!doctype html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{label}</title><meta name="description" content="{desc}"><link rel="canonical" href="{canonical}">
<meta property="og:title" content="{label}"><meta property="og:description" content="{desc}"><meta property="og:url" content="{canonical}">
<link rel="stylesheet" href="/abu-dhabi-events.css">
<script type="application/ld+json">{schema.replace("<", chr(92)+"u003c")}</script>
</head><body class="ad-event-page">
<a class="ad-event-skip" href="#main">Skip to content</a>
<main id="main">
<section class="ad-event-hero"><div class="ad-event-shell">
<div role="navigation" aria-label="Breadcrumb"><a href="{CITY}">Abu Dhabi</a>{f' / <a href="{HUB}">Events</a>' if t.route!=HUB else ''}</div>
<h1>{label}</h1><p>{escape(t.subtitle)}</p>
</div></section>
{section(t,related,directory)}
</main>
<footer class="ad-event-footer"><div class="ad-event-shell"><a href="/global">KOONAFA</a><a href="{HUB}">Abu Dhabi events</a><a href="mailto:hello@koonafa.com">Contact</a></div></footer>
</body></html>'''


def build_events(root, output, transform):
    topics = read_topics(root)
    for t in topics:
        path = file_for(output, t.route)
        if t.route == F1_PAGE:
            existing = path.read_text()
            existing = existing.replace("</head>", '<link rel="stylesheet" href="/abu-dhabi-events.css">\n</head>', 1)
            existing = re.sub(r"<title>[^<]*</title>", lambda _:f"<title>{escape(t.title)}</title>", existing, count=1)
            existing = existing.replace("</h1>", f"</h1><p>{escape(t.subtitle)}</p>", 1)
            related = [p for p in topics if p.source == "f1" and p.route != t.route][:4]
            assert "</main>" in existing
            path.write_text(existing.replace("</main>", section(t, related) + "\n</main>", 1))
        else:
            if path.exists():
                raise ValueError(f"Refusing to overwrite existing page {t.route}")
            path.parent.mkdir(parents=True, exist_ok=True)
            rendered, status = transform(html_page(t,topics), str(path.relative_to(output)))
            assert status == "inner"
            path.write_text(rendered)

    for route in [CITY, CITY+"mice-representation/"]:
        path = file_for(output, route)
        original = path.read_text()
        assert "</main>" in original
        original = original.replace("</head>", '<link rel="stylesheet" href="/abu-dhabi-events.css">\n</head>', 1)
        block = f'<aside class="ad-event-shell ad-event-related" aria-label="Abu Dhabi events"><h2>Abu Dhabi Trade Events &amp; Group Travel</h2><ul><li><a href="{HUB}">Browse the Abu Dhabi events directory</a></li><li><a href="{topics[0].route}">Plan group logistics for ADNEC</a></li></ul></aside>'
        path.write_text(original.replace("</main>", block + "\n</main>", 1))

    sitemap = "sitemap-abu-dhabi-events.xml"
    paths = [t.route for t in topics if t.route != F1_PAGE]
    (output/sitemap).write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"<url><loc>{BASE}{path}</loc></url>\n" for path in paths)+"</urlset>\n")
    index = output/"sitemap-index.xml"
    contents = index.read_text()
    assert sitemap not in contents and "</sitemapindex>" in contents
    index.write_text(contents.replace("</sitemapindex>", f"  <sitemap><loc>{BASE}/{sitemap}</loc></sitemap>\n</sitemapindex>",1))
    print(f"Abu Dhabi events: {len(topics)} intent pages ({len(paths)} new URLs, one canonical reused)")
