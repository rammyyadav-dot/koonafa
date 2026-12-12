"""Build canonical GSA hubs and migrate existing GSA intent owners."""
import csv
import json
import posixpath
import re
from html import escape, unescape
from urllib.parse import urlsplit

from build_uae_gsa import BASE, FOOTER, ROOT, link, load as load_uae, update_block, write
from build_uae_gsa_dual_hub import load_rows
from dubai_gsa_conversion import DUBAI_ROUTE, render as render_dubai

HUB = "/gsa/"
COUNTRIES = {
    "uae": ("United Arab Emirates", "en-AE", "Compare Dubai’s trade distribution, Abu Dhabi’s institutional buyer channels and Ras Al Khaimah’s resort programmes. Define which passenger, cargo and hospitality workflows need separate commercial authority."),
    "india": ("India", "en-IN", "Build an India outbound sales plan across passenger airlines, cargo, hospitality, DMCs, MICE, tourism boards, mobility, attractions, trade distribution and travel technology. Use a national brief for coverage across several source markets."),
    "saudi-arabia": ("Saudi Arabia", "en-SA", "Compare Riyadh’s corporate, institutional and events opportunities with Jeddah’s leisure, hotel and group-travel briefs. Confirm the parties responsible for any aviation or pilgrimage operating requirements before quoting."),
    "qatar": ("Qatar", "en-QA", "Use Doha to assess local aviation distribution, corporate travel and meetings demand. Start with the routes, buyer accounts or hotel inventory the principal can support."),
    "oman": ("Oman", "en-OM", "Use Muscat to assess corporate and leisure trade coverage for Oman itineraries. Start with a quote-ready hotel and ground package and test arrival connections before broadening outreach."),
}
SERVICE_NAMES = {
    "airline-gsa": "Passenger Airline GSA", "cargo-gssa": "Cargo GSSA",
    "hotel-representation": "Hotel & Resort Representation", "dmc-representation": "Overseas DMC Representation",
    "tourism-board-marketing": "Tourism Board Marketing", "wedding-tourism-gsa": "Wedding Tourism GSA",
    "corporate-tmc-representation": "Corporate Travel & TMC Representation", "travel-tech-saas": "Travel Tech & SaaS Representation",
}
SHORT_UAE = {
    "3": "airline-gsa", "4": "cargo-gssa", "5": "airline-gsa", "6": "cargo-gssa",
    "8": "hotel-representation", "9": "hotel-representation", "13": "dmc-representation",
    "14": "dmc-representation", "15": "tourism-board-marketing", "16": "tourism-board-marketing",
    "51": "dubai-vs-abu-dhabi", "52": "gsa-vs-branch-office", "53": "gsa-vs-gssa-aviation",
    "71": "airline-gsa-commission-structure", "72": "iata-bsp-cass-compliance",
}
EXACT_UAE = {
    "10": "/gsa/uae/cargo-gssa/", "97": "/gsa/uae/dual-hub-representation/",
    "100": "/gsa/uae/request-a-proposal/", "96": "/gsa/uae/agency-onboarding/",
}
INDIA_CITY = {
    "airline-gsa-mumbai": ("mumbai", "airline-gsa"),
    "airline-gsa-delhi": ("delhi-ncr", "airline-gsa"),
    "hotel-representation-mumbai": ("mumbai", "hotel-representation"),
    "hotel-representation-delhi": ("delhi-ncr", "hotel-representation"),
    "dmc-representation-mumbai": ("mumbai", "dmc-representation"),
    "dmc-representation-delhi": ("delhi-ncr", "dmc-representation"),
    "event-representation-mumbai": ("mumbai", "event-representation"),
}
ALIASES = {
    "/GSA": HUB, "/global/UAE/gsa/": "/gsa/uae/", "/uae-gsa/": "/gsa/uae/",
    "/uae-gsa/dubai/": "/gsa/uae/dubai/", "/uae-gsa/abu-dhabi/": "/gsa/uae/abu-dhabi/",
    "/uae-gsa/guides-comparisons/": "/gsa/guides/", "/india-gsa/": "/gsa/india/",
    "/global/UAE/dubai/": "/gsa/uae/dubai/", "/cargo-gssa-dubai/": "/gsa/uae/dubai/cargo-gssa/",
    "/hotel-representation-india/": "/gsa/india/hotel-representation/",
    "/global/india/airline-representation-in-india/passenger-gsa-india/": "/gsa/india/passenger-airline-gsa/",
    "/gsa/passenger-airline-gsa-india": "/gsa/india/passenger-airline-gsa/",
    "/uae-dubai-services/": "/gsa/uae/dubai/",
}
SCHEMA = re.compile(r'<script type="application/ld\+json">(.*?)</script>', re.S)
LOC = re.compile(r'<url>\s*<loc>([^<]+)</loc>.*?</url>[^\S\n]*\n?', re.S)
ATTR = re.compile(r'(\b(?:href|src)=["\'])([^"\']+)(["\'])')


def read_tsv(name):
    with (ROOT / "config" / name).open(encoding="utf-8") as source:
        return list(csv.DictReader(source, delimiter="\t"))


def file_for(route):
    return ROOT / route.strip("/") / "index.html"


def title_of(html):
    return unescape(re.search(r"<title>(.*?)</title>", html, re.S)[1]).split(" | ")[0]


def inventory():
    redirects = dict(ALIASES)
    sources = {}

    def move(old, new, file=None):
        assert new not in sources, (old, new)
        sources[new] = file or file_for(old)
        assert sources[new].is_file(), old
        redirects[old] = new

    for row in load_rows():
        id_, old = row["id"], row["path"]
        tail = SHORT_UAE.get(id_, old.strip("/").split("/")[-1])
        city = row["market"]
        if id_ in ("1", "2"):
            # The original commercial editorial becomes the new city hub.
            target = f"{HUB}uae/{city}/"
        elif id_ in EXACT_UAE:
            target = EXACT_UAE[id_]
        else:
            target = f"{HUB}{'guides' if city == 'guides-comparisons' else 'uae/' + city}/{tail}/"
        move(old, target)

    for row in load_uae():
        old = row["path"]
        if old in redirects:
            continue
        if row["city"] in {"D", "A"}:
            tail = old.strip("/").split("/")[-1]
            if tail == "aviation-and-tourism-gsa-uae":
                move(old, "/gsa/uae/aviation-and-tourism-gsa/")
            elif tail == "travel-trade-representation":
                redirects[old] = "/gsa/uae/abu-dhabi/"
            elif tail == "hotel-global-sales-office-dubai":
                redirects[old] = "/gsa/uae/dubai/hotel-representation/"
            elif tail == "destination-marketing-representation":
                redirects[old] = "/gsa/uae/abu-dhabi/tourism-board-marketing/"
            elif tail in {"hotel-corporate-rfp", "destination-coop-marketing", "tourism-board-trade-training",
                          "dmc-representation-contract", "hotel-representation-fees", "hotel-representation-selection",
                          "what-is-an-airline-gsa"}:
                if tail == "hotel-corporate-rfp":
                    redirects[old] = "/gsa/uae/abu-dhabi/corporate-hotel-rfp-abu-dhabi/"
                else:
                    move(old, f"/gsa/guides/{tail}/")
            elif re.search(r"representation|agency-partnerships|route-launch", tail):
                city = {"D": "dubai", "A": "abu-dhabi"}[row["city"]]
                move(old, f"/gsa/uae/{city}/{tail}/")
            continue
        tail = old.strip("/").split("/")[-1]
        if tail == "ras-al-khaimah-gsa-representation":
            target = "/gsa/uae/ras-al-khaimah/"
        else:
            suffix = {"resort-representation-ras-al-khaimah": "hotel-representation",
                      "tourism-board-representation-ras-al-khaimah": "tourism-board-marketing"}.get(tail, tail)
            target = f"/gsa/uae/ras-al-khaimah/{suffix}/"
        move(old, target)

    for file in sorted((ROOT / "gsa").glob("*.html")):
        if file.stem == "index":
            continue
        html = file.read_text(encoding="utf-8")
        old = f"/gsa/{file.stem}"
        if f'<link rel="canonical" href="{BASE}{old}">' not in html or 'content="noindex' in html:
            continue
        if file.stem in INDIA_CITY:
            city, vertical = INDIA_CITY[file.stem]
            target = f"/gsa/india/{city}/{vertical}/"
        else:
            target = f"/gsa/india/{file.stem.removesuffix('-india')}/"
        move(old, target, file)

    move("/global/india/airline-representation-in-india/passenger-gsa-india/", "/gsa/india/passenger-airline-gsa/")
    return sources, redirects


def breadcrumb(route, labels):
    parts = route.strip("/").split("/")
    steps = [("Koonafa Global", "/")] + [(labels.get(path, path.strip("/").split("/")[-1].replace("-", " ").title()), path)
             for n in range(1, len(parts) + 1) if (path := "/" + "/".join(parts[:n]) + "/")]
    nav = '<nav class="gsa-network-crumbs" aria-label="GSA breadcrumb">' + " / ".join(
        link(label, path) if path != route else f'<span aria-current="page">{escape(label)}</span>' for label, path in steps
    ) + "</nav>"
    schema = {"@type": "BreadcrumbList", "@id": BASE + route + "#gsa-breadcrumbs",
              "itemListElement": [{"@type": "ListItem", "position": i, "name": label, "item": BASE + path}
                                  for i, (label, path) in enumerate(steps, 1)]}
    return nav, schema


def markup(data):
    return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("<", "\\u003c") + "</script>"


def rewrite_links(html, redirects, old_route):
    def replace(match):
        url = match[2]
        parts = urlsplit(url)
        if parts.netloc and parts.netloc not in {"www.koonafa.com", "koonafa.com"}:
            return match[0]
        path = parts.path
        if not path or parts.scheme and not parts.netloc:
            return match[0]
        if not path.startswith("/"):
            parent = old_route if old_route.endswith("/") else posixpath.dirname(old_route) + "/"
            path = posixpath.normpath(parent + path) + ("/" if path.endswith("/") else "")
        target = redirects.get(path, path)
        url = (BASE if parts.netloc else "") + target + ("?" + parts.query if parts.query else "") + ("#" + parts.fragment if parts.fragment else "")
        return match[1] + url + match[3]
    return ATTR.sub(replace, html)


def siblings(items):
    return '<ul class="gsa-network-links">' + "".join(f"<li>{link(label, path)}</li>" for label, path in items) + "</ul>"


def comparison(route):
    if route not in ("/gsa/uae/dubai/", "/gsa/uae/abu-dhabi/"):
        return ""
    return '<section><h2>Dubai and Abu Dhabi commercial desks</h2><dl class="gsa-network-compare">' + (
        "<div><dt>Dubai · DXB and DWC</dt><dd>Retail agencies, wholesale channels, DIFC corporate accounts and Dubai forwarders.</dd></div>"
        "<div><dt>Abu Dhabi · AUH</dt><dd>Institutional travel buyers, corporate procurement and AUH carrier and freight accounts.</dd></div>"
        "</dl><p>" + link("Compare Dubai and Abu Dhabi mandates", "/gsa/guides/dubai-vs-abu-dhabi/") + "</p></section>")


def city_sections(route, city, labels, children):
    country = city["country"]
    country_route = f"{HUB}{country}/"
    other_cities = [(other["name"], path) for path, other in CITIES.items() if path != route and other["country"] == country]
    corridor = [(labels[HUB + entry + "/"], HUB + entry + "/") for entry in city["corridors"].split(";")]
    return f'''<section><h2>Commercial scope</h2><p>{escape(city["positioning"])}</p>
<h3>Buyer checkpoint</h3><p>{escape(city["checkpoint"])}</p>
<p>{link(COUNTRIES[country][0] + " GSA", country_route)}</p></section>
<section><h2>Services in {escape(city["name"])}</h2>{siblings(children.get(route, [])) if children.get(route) else '<p>Contact the commercial desk to discuss a city-specific mandate.</p>'}</section>
{comparison(route)}
<section><h2>Outbound &amp; Inbound Corridor Partners</h2>{siblings(corridor)}</section>
{f'<section><h2>Other {escape(COUNTRIES[country][0])} commercial desks</h2>{siblings(other_cities)}</section>' if other_cities else ''}'''


CITIES = {f'{HUB}{row["country"]}/{row["city"]}/': row for row in read_tsv("gsa-network-cities.tsv")}
SERVICES = {f'{HUB}{row["market"]}/{row["service"]}/': row for row in read_tsv("gsa-network-services.tsv")}
HUB_LABELS = {HUB: "Global GSA Network", "/gsa/guides/": "GSA Guides", **{
    f"{HUB}{country}/": info[0] for country, info in COUNTRIES.items()
}, **{path: city["name"] for path, city in CITIES.items()}}
FAQ_QUESTION = "What should I send to scope a representation mandate?"


def alternate_tags(route):
    family = {HUB: "x-default", **{f"{HUB}{key}/": value[1] for key, value in COUNTRIES.items()}}
    if route not in family:
        return ""
    return "\n".join(f'<link rel="alternate" hreflang="{lang}" href="{BASE}{path}">' for path, lang in family.items())


def network_nav():
    markets = [*[(info[0], f"{HUB}{key}/") for key, info in COUNTRIES.items()], *[
        (city["name"], path) for path, city in CITIES.items()
    ]]
    mandates = [(SERVICE_NAMES[key], f"/gsa/uae/dubai/{key}/")
                for key in ("airline-gsa", "cargo-gssa", "hotel-representation", "dmc-representation", "tourism-board-marketing")]
    return f'''<details class="gsa-network-menu"><summary>Global GSA Network</summary>
<div class="gsa-network-flyout"><div><strong>Markets</strong>{siblings(markets)}</div>
<div><strong>Core mandates</strong>{siblings(mandates + [("Global GSA overview", HUB), ("GSA guides", "/gsa/guides/")])}</div></div></details>'''


def service_org(route, city):
    return {"@type": "Organization", "@id": BASE + route + "#organisation", "name": "Koonafa Global",
            "url": BASE + route, "email": "Hello@koonafa.com",
            "areaServed": {"@type": "City", "name": city["name"],
                           "containedInPlace": {"@type": "Country", "name": COUNTRIES[city["country"]][0]}}}


def faq_entry(question, answer):
    return {"@type": "Question", "name": question, "acceptedAnswer": {"@type": "Answer", "text": answer}}


def make_page(route, label, description, content, labels):
    nav, crumb = breadcrumb(route, labels)
    graph = [crumb, {"@type": "WebPage", "name": label, "url": BASE + route, "breadcrumb": {"@id": crumb["@id"]}}]
    if city := CITIES.get(route):
        graph += [service_org(route, city), {"@type": "FAQPage", "mainEntity": [faq_entry(FAQ_QUESTION, city["checkpoint"])]}]
        content += f'<section><h2>Frequently asked questions</h2><details><summary>{FAQ_QUESTION}</summary><p>{escape(city["checkpoint"])}</p></details></section>'
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{escape(label)} | Koonafa Global</title>
<meta name="description" content="{escape(description, quote=True)}"><link rel="canonical" href="{BASE}{route}">
{alternate_tags(route)}
<link rel="icon" href="/favicon.svg"><link rel="stylesheet" href="/gsa/network.css"><link rel="stylesheet" href="/global-footer.css">
{markup({"@context": "https://schema.org", "@graph": graph})}</head>
<body class="gsa-network"><a class="gsa-network-skip" href="#main">Skip to content</a>
<header class="gsa-network-header">{link("Koonafa Global", "/")}{network_nav()}</header>
<main id="main">{nav}<section class="gsa-network-hero"><div><h1>{escape(label)}</h1>
<p>{escape(description)}</p>{link("Discuss a mandate", "mailto:Hello@koonafa.com")}</div></section>
<div class="gsa-network-content">{content}</div></main>{FOOTER}</body></html>'''


def migrate(route, file, redirects, labels, children):
    original = file.read_text(encoding="utf-8")
    canonical = re.search(r'<link rel="canonical" href="' + re.escape(BASE) + r'([^"]+)"', original)[1]
    html = rewrite_links(original.replace(BASE + canonical + '"', BASE + route + '"')
                         .replace(BASE + canonical + "#", BASE + route + "#"), redirects, canonical)
    nav, crumb = breadcrumb(route, labels)
    # Retain FAQ and service data while replacing the old breadcrumb chain.
    def schema(match):
        data = json.loads(match[1])
        entries = data.get("@graph", [data]) if isinstance(data, dict) else data
        kept = [entry for entry in entries if entry.get("@type") != "BreadcrumbList"]
        for entry in kept:
            if entry.get("@type") == "WebPage":
                entry["breadcrumb"] = {"@id": crumb["@id"]}
        return markup({"@context": "https://schema.org", "@graph": [*kept, crumb]})

    html = SCHEMA.sub(schema, html, count=1)
    html = re.sub(r'<nav\b[^>]*aria-label="Breadcrumb"[^>]*>.*?</nav>', "", html, flags=re.S | re.I)
    if 'href="/gsa/network.css"' not in html:
        html = html.replace("</head>", '<link rel="stylesheet" href="/gsa/network.css"></head>', 1)
    html = re.sub(r"(<main\b[^>]*>)", lambda m: m[1] + nav, html, count=1)
    if route == DUBAI_ROUTE:
        city = CITIES[route]
        corridors = [(labels[HUB + entry + "/"], HUB + entry + "/") for entry in city["corridors"].split(";")]
        return render_dubai(html, children[route], corridors, service_org(route, city))
    sections = []
    if city := CITIES.get(route):
        sections.append(city_sections(route, city, labels, children))
        sections.append(f"<section><h2>Scoping FAQ</h2><details><summary>{FAQ_QUESTION}</summary><p>{escape(city['checkpoint'])}</p></details></section>")
        # Use a separate graph for organisation and add the new visible FAQ to any retained FAQ node.
        def city_schema(match):
            data = json.loads(match[1])
            graph = data["@graph"]
            graph.append(service_org(route, city))
            faq = next((item for item in graph if item.get("@type") == "FAQPage"), None)
            if faq is None:
                faq = {"@type": "FAQPage", "mainEntity": []}
                graph.append(faq)
            faq["mainEntity"].append(faq_entry(FAQ_QUESTION, city["checkpoint"]))
            return markup(data)
        html = SCHEMA.sub(city_schema, html, count=1)
    else:
        parent = route.rstrip("/").rsplit("/", 1)[0] + "/"
        context = [(labels.get(parent, "Market overview"), parent), ("GSA decision guides", "/gsa/guides/")]
        if route == "/gsa/india/mumbai/hotel-representation/":
            context.append(("Dubai hotel representation", "/gsa/uae/dubai/hotel-representation/"))
        sections.append("<section><h2>Related market resources</h2>" + siblings(context) + "</section>")
    if route == "/gsa/guides/iata-bsp-cass-compliance/":
        sections.append('<section><h2>Passenger BSP and cargo CASS responsibilities</h2>'
                        '<p>Compare who reports, invoices and settles transactions for each activity. A commercial appointment does not by itself establish participation or settlement authority.</p>' +
                        siblings([("IATA Billing & Settlement Plan", "https://www.iata.org/en/services/finance/bsp"),
                                  ("IATA Cargo Accounts Settlement Systems", "https://www.iata.org/en/services/finance/cass/")]) + "</section>")
    return html.replace("</main>", '<div class="gsa-network-content">' + "".join(sections) + "</div></main>", 1)


def aliases(redirects, live):
    rules = {}
    for old, new in redirects.items():
        stem = old.rstrip("/")
        suffixes = [stem, stem + "/", stem + "/index.html"]
        if stem in {"/GSA", "/india-gsa", "/cargo-gssa-dubai", "/hotel-representation-india"} or not old.endswith("/"):
            suffixes.append(stem + ".html")
        for variant in suffixes:
            if variant not in live:
                assert rules.setdefault(variant, new) == new, variant
    for route in live:
        rules.setdefault(route.rstrip("/"), route)
        rules.setdefault(route + "index.html", route)
    assert all(source not in live and target in live for source, target in rules.items())
    return rules


def publish_index(routes, redirects):
    sitemap = ROOT / "sitemap-gsa.xml"
    for file in ROOT.glob("sitemap*.xml"):
        if file.name in {"sitemap-index.xml", sitemap.name}:
            continue
        html = file.read_text(encoding="utf-8")
        updated = LOC.sub(lambda m: "" if urlsplit(m[1]).path in redirects or urlsplit(m[1]).path in routes else m[0], html)
        if html != updated:
            write(file, updated)
    urls = "\n".join(f"<url><loc>{BASE}{route}</loc></url>" for route in sorted(routes))
    write(sitemap, '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + urls + "\n</urlset>\n")
    index = ROOT / "sitemap-index.xml"
    write(index, update_block(index.read_text(), "GSA NETWORK SITEMAP",
                              f"<sitemap><loc>{BASE}/sitemap-gsa.xml</loc></sitemap>", "</sitemapindex>"))


def build():
    sources, redirects = inventory()
    labels = {route: title_of(file.read_text(encoding="utf-8")) for route, file in sources.items()}
    labels.update(HUB_LABELS)
    labels.update({route: f'{SERVICE_NAMES[data["service"]]} in {CITIES[route.rsplit("/", 2)[0] + "/"]["name"]}'
                   for route, data in SERVICES.items()})
    routes = set(labels)
    children = {}
    for route in sorted(routes - {HUB}):
        parent = route.rstrip("/").rsplit("/", 1)[0] + "/"
        children.setdefault(parent, []).append((labels[route], route))

    rules = aliases(redirects, routes)
    for route, file in sources.items():
        write(file_for(route), migrate(route, file, rules, labels, children))
    for route in sorted(routes - set(sources)):
        label = labels[route]
        if city := CITIES.get(route):
            label += " GSA Representation"
            description = f'{city["gateway"]} | {city["name"]} commercial representation and travel trade coverage.'
            content = city_sections(route, city, labels, children)
        elif service := SERVICES.get(route):
            description = service["description"]
            city_route = route.rsplit("/", 2)[0] + "/"
            content = f"<section><h2>How to measure delivery</h2><p>{escape(service['measure'])}</p>"
            content += siblings([(CITIES[city_route]["name"] + " GSA hub", city_route), ("GSA decision guides", "/gsa/guides/")]) + "</section>"
        else:
            country = route.strip("/").split("/")[-1]
            description = COUNTRIES[country][2] if country in COUNTRIES else (
                "Compare market entry, sales authority, settlement responsibilities and commercial terms across representation mandates."
                if route == "/gsa/guides/" else "Explore commercial representation for airlines, cargo operators, hotels, destination companies and tourism organisations.")
            content = f"<section><h2>{'Markets and guides' if route == HUB else 'Explore the directory'}</h2>{siblings(children[route])}</section>"
            if route == HUB:
                content += "<section><h2>Browse city desks</h2>" + siblings([(city["name"], path) for path, city in CITIES.items()]) + "</section>"
        write(file_for(route), make_page(route, label, description, content, labels))

    rule_file = ROOT / "_redirects"
    original = rule_file.read_text()
    original = re.sub(r"# GSA NETWORK REDIRECTS START\n.*?# GSA NETWORK REDIRECTS END\n?", "", original, flags=re.S)
    lines = []
    for line in original.splitlines():
        parts = line.split()
        if len(parts) == 3 and parts[0].startswith("/"):
            if parts[0] in rules:
                continue
            parts[1] = rules.get(parts[1], redirects.get(parts[1], parts[1]))
            line = " ".join(parts)
        lines.append(line)
    block = "\n".join(f"{old} {new} 301" for old, new in sorted(rules.items()))
    write(rule_file, "\n".join(lines).rstrip() + "\n\n# GSA NETWORK REDIRECTS START\n" + block + "\n# GSA NETWORK REDIRECTS END\n")
    publish_index(routes, rules)
    for filename in ("index.html", "global.html", "global/UAE/index.html"):
        file = ROOT / filename
        old = file.read_text(encoding="utf-8")
        new = rewrite_links(old, rules, "/" + filename)
        if filename == "index.html":
            new = new.replace(">GSA</a>", ">Global GSA Network</a>")
            if "/gsa/network.css" not in new:
                new = new.replace("</head>", '<link rel="stylesheet" href="/gsa/network.css"></head>', 1)
            new = re.sub(r"<li><!-- GSA NETWORK MENU START -->.*?<!-- GSA NETWORK MENU END --></li>",
                         '<li><a href="' + BASE + HUB + '">Global GSA Network</a></li>', new, flags=re.S)
            row = '<li><a href="' + BASE + HUB + '">Global GSA Network</a></li>'
            new = new.replace(row, '<li><!-- GSA NETWORK MENU START -->' + network_nav() +
                              '<!-- GSA NETWORK MENU END --></li>', 1) if row in new else new
        if old != new:
            write(file, new)

    with (ROOT / "docs/GSA_NETWORK_REDIRECTS.csv").open("w", encoding="utf-8", newline="") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["Legacy URL", "Canonical target", "Status"])
        writer.writerows((old, new, 301) for old, new in sorted(redirects.items()))
    print(f"Built {len(routes)} canonical GSA pages and {len(rules)} exact redirect rules")


if __name__ == "__main__":
    from build_france_dmc import publish as publish_france

    build()
    publish_france()
