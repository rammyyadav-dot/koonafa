#!/usr/bin/env python3
"""Render the Saudi Arabia hotel representation and hospitality marketing hub as static HTML.

Mirrors the India hub design (india/india.css). Content lives in scripts/saudi_content.py.
Run: python3 scripts/build_saudi_arabia.py [--check]
"""
from __future__ import annotations

import argparse
from html import escape
import json
from pathlib import Path
from urllib.parse import quote

from saudi_content import CLUSTERS, EXISTING, FEATURED, HUB as HUB_COPY

ROOT = Path(__file__).resolve().parents[1]
HOST = "https://www.koonafa.com"
HUB = "/saudi-arabia"
UPDATED = "2026-12-20"
SOCIAL = "/og-image.jpg"
COUNTRY = {"@type": "Country", "name": "Saudi Arabia", "identifier": "SA"}
FOOTER = (ROOT / "components/global-footer.template").read_text().strip()
PHOTO = "/saudi-arabia/media/saudi-arabia-hub-800.webp"
PHOTO_SMALL = "/saudi-arabia/media/saudi-arabia-hub-480.webp"
CREDIT = 'Photo: <a href="https://unsplash.com/photos/kingdom-centre-skyscraper-in-riyadh-_UxsPARhtOg" rel="noopener">Ibrahim Abdullah on Unsplash</a>'


def a(label, url, current=False):
    return f'<a href="{escape(url)}"{" aria-current=\"page\"" if current else ""}>{escape(label)}</a>'


def pages():
    """Flatten content into page records with urls."""
    out = {"hub": {"kind": "hub", "url": HUB, "path": ROOT / "saudi-arabia.html", "cluster": None, **HUB_COPY}}
    index = {}
    for key, cl in CLUSTERS.items():
        pillar = {"kind": "pillar", "cluster": key, "url": f"{HUB}/{key}/", "path": ROOT / "saudi-arabia" / key / "index.html", **cl["pillar"]}
        out[(key, None)] = pillar
        for art in cl["articles"]:
            rec = {"kind": "article", "cluster": key, "url": f"{HUB}/{key}/{art['slug']}/", "path": ROOT / "saudi-arabia" / key / art["slug"] / "index.html", **art}
            out[(key, art["slug"])] = rec
            index[art["slug"]] = rec
    return out, index


def seo_title(p):
    branded = f'{p["title"]} | Koonafa'
    return branded if len(branded) <= 60 else p["title"]


def crumbs(p):
    trail = [("Home", "/"), ("Global Hospitality", "/global"), ("Saudi Arabia", HUB)]
    if p["kind"] != "hub":
        trail.append((CLUSTERS[p["cluster"]]["label"], f"{HUB}/{p['cluster']}/"))
        if p["kind"] == "article":
            trail.append((p["title"], p["url"]))
    return trail


def faq_for(p):
    return p["faq"] if p["kind"] == "hub" else p.get("faq", [])


def list_links(items, directory=False):
    cls = "india-link-list india-directory" if directory else "india-link-list"
    return f'<ul class="{cls}">\n' + "\n".join(f"  <li>{a(l, u)}</li>" for l, u in items) + "\n</ul>"


def cards(entries):
    return "\n".join(f'<article class="focus india-card"><h3>{escape(t)}</h3><p>{escape(d)}</p>{a(l + " →", u)}</article>' for t, d, l, u in entries)


def schema(p, all_pages, index):
    canonical = HOST + p["url"]
    org = {"@type": "Organization", "@id": HOST + "/global#organization", "name": "Koonafa Global", "url": HOST + "/global", "email": "Hello@koonafa.com", "logo": HOST + "/favicon.svg", "image": HOST + SOCIAL}
    trail = crumbs(p)
    bc = {"@type": "BreadcrumbList", "@id": canonical + "#breadcrumbs", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": HOST + u} for i, (n, u) in enumerate(trail, 1)]}
    collection = p["kind"] in ("hub", "pillar")
    web = {"@type": "CollectionPage" if collection else "WebPage", "@id": canonical + "#webpage", "url": canonical, "name": p["title"], "description": p["description"], "inLanguage": "en-QA",
           "publisher": {"@id": org["@id"]}, "breadcrumb": {"@id": bc["@id"]}, "abstract": p["lead"], "spatialCoverage": [COUNTRY], "dateModified": UPDATED, "primaryImageOfPage": {"@id": canonical + "#image"}}
    img = {"@type": "ImageObject", "@id": canonical + "#image", "url": HOST + SOCIAL, "width": 1200, "height": 630, "caption": "Koonafa Global hospitality and tourism"}
    graph = [org, web, bc, img]
    if collection:
        if p["kind"] == "hub":
            items = [(c["label"], f"{HUB}/{k}/") for k, c in CLUSTERS.items()]
        else:
            items = [(x["title"], f"{HUB}/{p['cluster']}/{x['slug']}/") for x in CLUSTERS[p["cluster"]]["articles"]]
        lst = {"@type": "ItemList", "@id": canonical + "#directory", "numberOfItems": len(items), "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "url": HOST + u} for i, (n, u) in enumerate(items, 1)]}
        web["mainEntity"] = {"@id": lst["@id"]}
        graph.append(lst)
        graph.append({"@type": "Service", "@id": canonical + "#service", "name": p["title"], "serviceType": "Hotel representation and hospitality marketing", "description": p["description"], "url": canonical, "provider": {"@id": org["@id"]}, "areaServed": COUNTRY})
    else:
        art = {"@type": "Article", "@id": canonical + "#article", "headline": p["title"], "description": p["description"], "abstract": p["lead"], "inLanguage": "en-QA", "dateModified": UPDATED,
               "spatialCoverage": [COUNTRY], "mainEntityOfPage": {"@id": web["@id"]}, "articleSection": CLUSTERS[p["cluster"]]["label"], "author": {"@id": org["@id"]}, "publisher": {"@id": org["@id"]}, "image": {"@id": img["@id"]}}
        web["mainEntity"] = {"@id": art["@id"]}
        graph.append(art)
    faqs = faq_for(p)
    if faqs:
        graph.append({"@type": "FAQPage", "@id": canonical + "#questions", "isPartOf": {"@id": web["@id"]}, "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": t}} for q, t in faqs]})
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("<", "\\u003c")


def faq_html(faqs, title):
    if not faqs:
        return ""
    body = "".join(f"<details><summary>{escape(q)}</summary><p>{escape(t)}</p></details>" for q, t in faqs)
    return f'''<section class="section cream" id="questions">
  <div class="wrap">
    <h2 class="heading">{escape(title)}</h2>
    <div class="india-faq">{body}</div>
  </div>
</section>'''


def related_links(p, index):
    links = []
    if p["kind"] == "article":
        links.append((f"All {CLUSTERS[p['cluster']]['label'].lower()} topics", f"{HUB}/{p['cluster']}/"))
        for slug in p.get("related", []):
            r = index[slug]
            links.append((r["title"], r["url"]))
    return links


def topic_sections(p, index):
    sections = "".join(f"<h2>{escape(h)}</h2>\n      <p>{escape(t)}</p>\n      " for h, t in p["sections"])
    points = ""
    if p.get("points"):
        points = '<h2>Key points</h2>\n      <ul class="saudi-arabia-points">' + "".join(f"<li>{escape(x)}</li>" for x in p["points"]) + "</ul>"
    links = related_links(p, index)
    links.append(("Saudi Arabia representation package from $350/month", "/global/gulf-representation/saudi-arabia/"))
    if p["kind"] == "article" and p["cluster"] == "representation":
        links.append(("Riyadh hotel representation and GSA", "/gsa/saudi-arabia/riyadh/"))
    if p["kind"] == "pillar":
        links = [("Saudi Arabia hub", HUB), ("Saudi Arabia representation package from $350/month", "/global/gulf-representation/saudi-arabia/"), ("Saudi Arabia GSA hub", "/gsa/saudi-arabia/")]
    out = f'''<section class="section" id="overview">
  <div class="wrap india-copy-layout">
    <div class="india-copy">
      {sections}{points}
    </div>
    <aside class="india-related" aria-labelledby="related-title">
      <h2 id="related-title">Related reading</h2>
      {list_links(links)}
    </aside>
  </div>
</section>'''
    if p["kind"] == "pillar":
        arts = [(x["title"], f"{HUB}/{p['cluster']}/{x['slug']}/") for x in CLUSTERS[p["cluster"]]["articles"]]
        out += f'''
<section class="section cream" id="topics">
  <div class="wrap">
    <h2 class="heading">Explore {escape(CLUSTERS[p["cluster"]]["label"].lower())}</h2>
    {list_links(arts, directory=True)}
  </div>
</section>'''
    return out + "\n" + faq_html(faqs := p.get("faq", []), "Frequently asked questions")


def hub_sections(p, index):
    pillars = [(c["label"], c["blurb"], "Explore " + c["label"].lower(), f"{HUB}/{k}/") for k, c in CLUSTERS.items()]
    featured = [(index[s]["title"], index[s]["description"], "Read " + index[s]["title"].lower(), index[s]["url"]) for _, s in FEATURED]
    dest = [(x["title"], f"{HUB}/destinations/{x['slug']}/") for x in CLUSTERS["destinations"]["articles"]]
    groups = {
        "Representation & GSA": [("Hotel sales & representation in Saudi Arabia", f"{HUB}/representation/")] + [(x["title"], f"{HUB}/representation/{x['slug']}/") for x in CLUSTERS["representation"]["articles"]] + [e for e in EXISTING if "GSA" in e[0] or "representation" in e[0].lower()],
        "Digital marketing & direct bookings": [("Hotel digital marketing in Saudi Arabia", f"{HUB}/digital-marketing/")] + [(x["title"], f"{HUB}/digital-marketing/{x['slug']}/") for x in CLUSTERS["digital-marketing"]["articles"]],
        "Revenue & distribution": [("Hotel revenue & distribution in Saudi Arabia", f"{HUB}/revenue-distribution/")] + [(x["title"], f"{HUB}/revenue-distribution/{x['slug']}/") for x in CLUSTERS["revenue-distribution"]["articles"]],
        "Guides & market planning": [("Saudi Arabia hotel marketing & representation guides", f"{HUB}/guides/")] + [(x["title"], f"{HUB}/guides/{x['slug']}/") for x in CLUSTERS["guides"]["articles"]],
    }
    details = "\n".join(f"<details><summary>{escape(g)}</summary>{list_links(dict.fromkeys(items).keys() and list(dict.fromkeys(items)), directory=True)}</details>" for g, items in groups.items())
    crosslinks = "\n".join(a(l, u) for l, u in EXISTING)
    return f'''<section class="section" id="explore">
  <div class="wrap">
    <div class="section-intro">
      <h2 class="heading">{escape(p["heading"])}</h2>
      <p>{escape(p["body"])}</p>
    </div>
    <div class="market-focus india-pillars">{cards(pillars)}</div>
    <p><a class="btn btn-gold" href="/global/gulf-representation/saudi-arabia/">Saudi Arabia representation package from $350/month</a> <a class="btn btn-light" href="/gsa/saudi-arabia/">Saudi Arabia GSA services</a></p>
  </div>
</section>
<section class="section cream" id="services" aria-labelledby="saudi-arabia-services-title">
  <div class="wrap">
    <h2 class="heading" id="saudi-arabia-services-title">Saudi Arabia services and market guides</h2>
    <p>Find representation, digital marketing, revenue and distribution support, and planning guides by topic.</p>
<nav class="crosslinks" aria-label="Featured Saudi Arabia services">
{crosslinks}
</nav>
    <div class="india-faq india-service-groups">{details}</div>
  </div>
</section>
<section class="section" id="destinations">
  <div class="wrap">
    <h2 class="heading">Saudi Arabia destination guides for hotels</h2>
    {list_links(dest, directory=True)}
  </div>
</section>
<section class="section cream" id="featured">
  <div class="wrap">
    <h2 class="heading">Featured guides and services</h2>
    <div class="market-focus">{cards(featured)}</div>
  </div>
</section>
{faq_html(p["faq"], "Questions about Saudi Arabia representation")}'''


def render(p, index, all_pages):
    canonical = HOST + p["url"]
    hub = p["kind"] == "hub"
    trail = crumbs(p)
    crumb_html = "\n".join(f'      <li>{a(n, u)}</li>' for n, u in trail[:-1]) + f'\n      <li aria-current="page">{escape(trail[-1][0])}</li>'
    email = "mailto:Hello@koonafa.com?subject=" + quote("Saudi Arabia enquiry — " + p["title"])
    title, desc = escape(p["title"]), escape(p["description"])
    social_title = escape(f'{p["title"]} | Koonafa Global')
    is_article = p["kind"] == "article"
    cluster_label = "Saudi Arabia market" if hub else CLUSTERS[p["cluster"]]["label"]
    extra_meta = (f'\n  <meta property="article:section" content="{escape(cluster_label)}">\n  <meta property="article:modified_time" content="{UPDATED}">' if is_article else "")
    photo = (f'\n      <img class="hero-photo" src="{PHOTO}" alt="Kingdom Centre tower, Riyadh" width="800" height="822" srcset="{PHOTO_SMALL} 480w, {PHOTO} 800w" '
             'sizes="(max-width: 720px) calc(100vw - 72px), 480px" decoding="async" fetchpriority="high">') if hub else ""
    credit = f'\n      <p class="saudi-arabia-credit">{CREDIT}</p>' if hub else ""
    nav = " ".join([a("Global", "/global"), a("Saudi Arabia", HUB, hub), a("GSA", "/gsa/"), a("About", "https://www.koonafa.com/About"), a("Gulf Packages", "/global/gulf-representation/")])
    body = hub_sections(p, index) if hub else topic_sections(p, index)
    contact_title = p["brief_heading"] if hub else "Discuss your Saudi Arabia brief"
    contact_copy = p["brief_body"] if hub else "Share your property, target audience and the dates or segments you want to grow."
    hero_class = "hero" if hub else "hero india-topic-hero"
    action = '<a class="btn btn-light" href="#services">Explore Saudi Arabia services</a>' if hub else ""
    return f'''<!doctype html>
<!-- Generated by scripts/build_saudi_arabia.py. Edit scripts/saudi_content.py to update copy. -->
<html lang="en-QA">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(seo_title(p))}</title>
  <meta name="description" content="{desc}">
  <meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">
  <meta name="geo.region" content="SA">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="{"article" if is_article else "website"}">{extra_meta}
  <meta property="og:site_name" content="Koonafa Global">
  <meta property="og:locale" content="en_US">
  <meta property="og:title" content="{social_title}">
  <meta property="og:description" content="{desc}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{HOST + SOCIAL}">
  <meta property="og:image:type" content="image/jpeg">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Koonafa Global hospitality and tourism">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{social_title}">
  <meta name="twitter:description" content="{desc}">
  <meta name="twitter:image" content="{HOST + SOCIAL}">
  <meta name="twitter:image:alt" content="Koonafa Global hospitality and tourism">
  <link rel="icon" type="image/svg+xml" href="/favicon.svg">
  <link rel="stylesheet" href="/india/fonts.css">
  <link rel="stylesheet" href="/global/UAE/emirates.css">
  <link rel="stylesheet" href="/india/india.css">
  <link rel="stylesheet" href="/saudi-arabia/saudi-arabia.css">
  <link rel="stylesheet" href="/global-footer.css">
  <script type="application/ld+json">{schema(p, all_pages, index)}</script>
</head>
<body class="india-page saudi-arabia-page">
  <a class="skip" href="#main-content">Skip to content</a>
  <header class="mast">
    <div class="wrap mast-inner">
      <a class="brand" href="/global" aria-label="Koonafa Global home">KOONAFA<small>Hospitality &amp; Tourism</small></a>
      <nav class="primary-nav" aria-label="Primary">{nav}
        <a href="/reports-and-resources/">Reports &amp; Resources</a><a class="nav-contact" href="#contact">Contact</a>
      </nav>
    </div>
  </header>
  <nav class="india-breadcrumbs" aria-label="Breadcrumb">
    <ol class="wrap">
{crumb_html}
    </ol>
  </nav>
  <main id="main-content" tabindex="-1">
    <section class="{hero_class}" aria-labelledby="page-title">{photo}{credit}
      <div class="wrap hero-body">
        <p class="eyebrow">{escape(cluster_label)}</p>
        <h1 id="page-title">{title}</h1>
        <p class="hero-lead" id="summary">{escape(p["lead"])}</p>
        <div class="btns"><a class="btn btn-gold" href="#contact">Discuss your project</a>{action}</div>
      </div>
    </section>
{body}
    <section class="callout" id="contact">
      <div class="wrap callout-inner">
        <div><h2>{escape(contact_title)}</h2><p>{escape(contact_copy)}</p></div>
        <a class="btn" href="{email}">Email Koonafa Global</a>
      </div>
    </section>
  </main>
{FOOTER}
</body>
</html>
'''


def sitemap(all_pages):
    urls = "".join(f"  <url><loc>{HOST}{p['url']}</loc><lastmod>{UPDATED}</lastmod></url>\n" for p in all_pages.values())
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}</urlset>\n'


def expected():
    all_pages, index = pages()
    files = {p["path"]: render(p, index, all_pages) for p in all_pages.values()}
    files[ROOT / "sitemap-saudi-arabia.xml"] = sitemap(all_pages)
    titles = [p["title"] for p in all_pages.values()]
    descs = [p["description"] for p in all_pages.values()]
    assert len(set(titles)) == len(titles), "duplicate titles"
    assert len(set(descs)) == len(descs), "duplicate descriptions"
    assert all(len(d) <= 160 for d in descs), [d for d in descs if len(d) > 160]
    for p in all_pages.values():
        for slug in p.get("related", []):
            assert slug in index, (p["title"], slug)
    return files


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    files = expected()
    if args.check:
        stale = [str(p.relative_to(ROOT)) for p, c in files.items() if not p.is_file() or p.read_text() != c]
        if stale:
            raise SystemExit("Stale Saudi Arabia output:\n" + "\n".join(stale))
        print(f"Verified {len(files) - 1} Saudi Arabia pages and sitemap.")
    else:
        for p, c in files.items():
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(c)
        print(f"Rendered {len(files) - 1} Saudi Arabia pages and sitemap.")


if __name__ == "__main__":
    main()
