"""Build the DMC destination directory, new guides, and sections on canonical owners."""
import json
import re
from collections import defaultdict
from html import escape
from urllib.parse import quote

from build_uae_gsa import BASE as HOST, ROOT, FOOTER, link, links, update_block

from dmc_conversion import EXIT, decision_blocks, faq, heading_for, hero, replace_hero, trust_strip

HUB = "/global/representation/dmc-destinations/"
NAV_LABEL = "India DMC Rep"
DIRECTORY_LABEL = "India DMC Rep Destinations & Trade Guides"
ASSET = "/india/media/dmc-hero"
PHONE = "919172712982"
ROWS = json.loads((ROOT / "config/dmc-destination-pages.json").read_text(encoding="utf-8"))
OWNERS = {row["path"]: row for row in ROWS if row["existing"]}
REPRESENTATION_PATH = "/gsa/dmc-representation-india"
OWNERS[REPRESENTATION_PATH] = {
    "title": "DMC Representation in India", "keyword": "DMC Representation in India",
    "tagline": "Build Indian trade relationships with clear account ownership",
    "category": "Representation",
    "lead": "Agree which products, territories and account segments the India trade desk should represent.",
    "check": "Test one enquiry and escalation before launching the wider mandate.",
    "path": REPRESENTATION_PATH,
}
CATEGORY_IDS = {
    "Outbound markets": "outbound", "India destinations": "domestic", "India trade cities": "cities",
    "Trade sourcing": "sourcing", "Trade operations": "operations", "Trade contracting": "contracting",
    "Representation": "representation",
}
GROUPED = defaultdict(list)
for row in ROWS:
    GROUPED[row["category"]].append(row)
assert len(ROWS) == len({row["path"] for row in ROWS}) == 100
assert all(len(heading_for(row["keyword"])) < 60 and len(row["tagline"].split()) < 12 for row in ROWS)
PAGES_BY_CATEGORY = {
    "Outbound markets": ("Quote one land programme for the same market, dates, group size and room basis.", "Check intercity transfers, inclusions and time-bound reservations."),
    "India destinations": ("Ask for a realistic day plan, accommodation location and named local service coordinator.", "Check room release, coach access and fallback plans for the most time-sensitive leg."),
    "India trade cities": ("Clarify where the local team starts and where an onward supplier takes over.", "Verify emergency contacts, confirmed vehicles and response time for arrival changes."),
    "Trade sourcing": ("Give shortlisted buyers or operators the same scope, dates and number of travellers.", "Assess the delivery evidence, change terms and rate ownership before making an appointment."),
    "Trade operations": ("Test the checklist on a provisional booking or a past departure before rolling it out.", "Assign the accountable owner, decision deadline and fallback for unresolved items."),
    "Trade contracting": ("Use the same target market, dates, currency and numbers for all trial quotes.", "Record what the operator has confirmed, what remains on option and who approves changes."),
    "Representation": ("Start with one source market and a named principal, product and commercial objective.", "Agree account ownership, timing and what will count as a qualified opportunity."),
}

def navigation():
    return f'<link rel="stylesheet" href="{HUB}dmc.css">\n<script defer src="{HUB}widget.js"></script>\n<script defer src="{HUB}conversion.js"></script>'

def whatsapp(topic):
    text = f"Hello Koonafa Global, I would like to discuss {topic}.\n\nCompany: \nTravel dates or launch window: \nGroup size or target buyers: \nServices or scope: "
    return f"https://wa.me/{PHONE}?text={quote(text)}"

def widget(topic):
    href = escape(whatsapp(topic), quote=True)
    return f"""<details class="dmc-wa" data-dmc-wa>
<summary aria-label="Open Koonafa Global WhatsApp enquiry">WhatsApp</summary>
<div class="dmc-wa-panel">
<strong>Koonafa Global</strong><button class="dmc-wa-close" type="button" data-dmc-wa-close aria-label="Close WhatsApp enquiry" hidden>×</button>
<p>Send us your trade brief for {escape(topic)}. Add your dates, group size or target buyers in WhatsApp.</p>
<a href="{href}">Chat on +91 91727 12982</a>
</div></details>"""

def page_name(row):
    return heading_for(row["keyword"])


def related(row):
    peers = [item for item in GROUPED[row["category"]] if item != row]
    if not peers:
        peers = ROWS[:3]
    return [(page_name(r), r["path"]) for r in peers[:3]] + [(f"Browse {NAV_LABEL} guides", HUB)]

QUOTE_CHECKS = {
    "Outbound markets": ("Equivalent land quote", "Give two operators the same dates, party size, room basis, currency and ground scope. Compare checkout costs, deposits and what each operator would do if a leg changes."),
    "India destinations": ("Ground readiness", "Ask for a day-by-day operating sheet with vehicles, local guides, activity confirmation and realistic travel windows. Ask who covers last-minute changes."),
    "India trade cities": ("Airport-to-programme handover", "Record the actual pickup point, flight windows, coach access and the team responsible beyond the city. Confirm who meets travellers when connections change."),
    "Trade sourcing": ("Comparable evidence", "Use the same brief for each bidder. Collect a sample quote, supplier responsibilities, inclusions and the named contact who can resolve exceptions."),
    "Trade operations": ("Acceptance record", "Before releasing the itinerary, log the confirmation, owner, deadline and fallback for the item named on this page. Share the decision with reservations and the buyer."),
    "Trade contracting": ("Commercial sign-off", "Record whether terms are contracted or provisional, when the option expires and who approves a deposit, amendment or release. Bring the same record into the sales handover."),
    "Representation": ("Mandate approval", "Record territories, account exclusions and the first measurable outcome. Agree who can approve rate changes, trade activity or extensions before an agency starts outreach."),
}


def brief(row):
    first, second = PAGES_BY_CATEGORY[row["category"]]
    proof_title, proof = QUOTE_CHECKS[row["category"]]
    return f"""<h2>What to scope</h2><p>{escape(row["lead"])}</p>
<h2>What to verify before you commit</h2><p>{escape(row["check"])}</p>
<h2>Build your trade brief</h2><ol><li>{escape(first)}</li><li>{escape(second)}</li>
<li>Confirm the deadline, operating responsibilities and change or cancellation terms in writing.</li></ol>
<h2>{escape(proof_title)}</h2><p>{escape(proof)}</p>"""

def enrich_existing(document, path):
    row = OWNERS.get(path)
    if row is None:
        return document
    display_name = page_name(row)
    title = escape(display_name, quote=True)
    document = re.sub(r'<script type="application/ld\+json">\s*\{[^<]*?"@type":\s*"FAQPage"[^<]*?</script>',
                      lambda m: "" if json.loads(m[0].split(">", 1)[1].rsplit("<", 1)[0]).get("@type") == "FAQPage" else m[0],
                      document)
    document, count = re.subn(r"<title>.*?</title>", lambda _: f"<title>{title}</title>", document, count=1, flags=re.S)
    assert count == 1, path
    for tag in ("og:title", "twitter:title"):
        pattern = rf'(<meta (?:property|name)="{tag}" content=")[^"]*(">)'
        document, found = re.subn(pattern, lambda m: m[1] + title + m[2], document, count=1)
        if not found:
            attribute = "property" if tag == "og:title" else "name"
            document = document.replace("</head>", f'<meta {attribute}="{tag}" content="{title}">\n</head>', 1)
    def update_page_name(match):
        graph = json.loads(match[1])
        for item in graph.get("@graph", [graph]):
            if item.get("url") == HOST + path and item.get("@type") in {"WebPage", "CollectionPage", "Service"}:
                item["name"] = display_name
            if item.get("@type") == "BreadcrumbList":
                for crumb in item.get("itemListElement", []):
                    if crumb.get("item") == HOST + path:
                        crumb["name"] = display_name
        encoded = json.dumps(graph, ensure_ascii=False).replace("<", "\\u003c")
        return f'<script type="application/ld+json">{encoded}</script>'
    document = re.sub(r'<script type="application/ld\+json">(.*?)</script>', update_page_name,
                      document, flags=re.S)
    partner = row["category"] == "Representation"
    new_hero = hero(display_name, row["tagline"], row["keyword"], partner=partner)
    if path == "/india/dmc/":
        new_hero += '<div class="dmc-convert-wrap"><p><a href="#trade">Browse travel trade topics</a> · <a href="#traveler">Browse traveller guides</a></p></div>'
    document = replace_hero(document, new_hero + trust_strip())
    section = f"""<section class="dmc-existing-brief" aria-label="DMC trade brief"><div class="wrap">
{brief(row)}{decision_blocks(partner)}{faq()}<p>{link("Discuss this DMC brief on WhatsApp", whatsapp(display_name))}</p>{links(related(row))}
</div></section>"""
    document = update_block(document, "DMC DESTINATION STYLES", navigation(), "</head>")
    document = update_block(document, "DMC DESTINATION BRIEF", section, "</main>")
    return update_block(document, "DMC WHATSAPP WIDGET", widget(display_name) + EXIT, "</body>")

def render(title, tagline, description, path, content, directory=False, row=None):
    url = HOST + path
    label = DIRECTORY_LABEL
    trails = [("Home", "/"), (NAV_LABEL, "/DMC")]
    if not directory:
        trails.append((label, HUB))
    trails.append((title, path))
    crumb_links = "".join(f"<li>{link(*item)}</li>" for item in trails[:-1])
    schema = {"@context": "https://schema.org", "@graph": [
        {"@type": "CollectionPage" if directory else "WebPage", "url": url, "name": title,
         "description": description, "inLanguage": "en-IN",
         "publisher": {"@type": "Organization", "name": "Koonafa Global", "url": HOST + "/global"}},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i, "name": name, "item": HOST + route}
            for i, (name, route) in enumerate(trails, 1)]}]}
    action = ("#directory", "Browse destinations") if directory else (whatsapp(title), "Discuss your brief on WhatsApp")
    document = f"""<!doctype html>
<!-- Generated by scripts/build_dmc_destinations.py -->
<html lang="en-IN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)}</title><meta name="description" content="{escape(description, quote=True)}">
<link rel="canonical" href="{url}"><meta name="robots" content="index,follow,max-image-preview:large">
<meta property="og:type" content="website"><meta property="og:title" content="{escape(title, quote=True)}">
<meta property="og:description" content="{escape(description, quote=True)}"><meta property="og:url" content="{url}">
<meta property="og:site_name" content="Koonafa Global"><meta property="og:image" content="{HOST}{ASSET}-1080.webp">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{escape(title, quote=True)}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/global/hotel-distribution/distribution.css">
{navigation()}<link rel="stylesheet" href="/global-footer.css">
<script type="application/ld+json">{json.dumps(schema, ensure_ascii=False).replace("<", chr(92) + "u003c")}</script>
</head><body><a class="skip" href="#main">Skip to content</a>
<header class="mast"><div class="wrap"><a class="wordmark" href="/global">KOONAFA</a>
<nav aria-label="Primary">{link(NAV_LABEL, "/DMC")}{link("Destinations & Trade Guides", HUB)}{link("Contact", "#contact")}</nav></div></header>
<nav class="breadcrumbs" aria-label="Breadcrumb"><ol class="wrap">{crumb_links}<li aria-current="page">{escape(title)}</li></ol></nav>
<main id="main"><section class="hero" aria-labelledby="page-title"><div class="wrap hero-layout">
<div><h1 id="page-title">{escape(title)}</h1><p>{escape(tagline)}</p>
<a class="button" href="{escape(action[0], quote=True)}">{action[1]}</a></div>
<img src="{ASSET}-1080.webp" srcset="{ASSET}-640.webp 640w, {ASSET}-1080.webp 1080w"
sizes="(max-width:740px) calc(100vw - 40px), 550px" width="1080" height="718" alt="" fetchpriority="high">
</div></section>
{content}
<section class="inquiry" id="contact"><div class="wrap"><h2>Share your trade brief</h2>
<p>Include your company, destination, dates, group size or target buyers and the ground services you need.</p>
<div class="actions"><a class="button dark" href="{escape(whatsapp(title), quote=True)}">WhatsApp +91 91727 12982</a>
<a class="button" href="mailto:Hello@koonafa.com?subject={quote(title)}">Email Koonafa</a></div>
</div></section></main>
{FOOTER}
{widget(title)}
</body></html>"""
    if row:
        document = replace_hero(
            document, hero(heading_for(row["keyword"]), tagline, row["keyword"],
                           partner=row["category"] == "Representation") + trust_strip())
        document = document.replace("</body>", EXIT + "\n</body>", 1)
    return document


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")

def build():
    for row in ROWS:
        relative = row["path"].strip("/")
        path = ROOT / (relative + ".html" if not row["path"].endswith("/") else relative + "/index.html")
        if row["existing"]:
            write(path, enrich_existing(path.read_text(encoding="utf-8"), row["path"]))
        else:
            body = f"""<div class="wrap content"><article>{brief(row)}{decision_blocks(row["category"] == "Representation")}{faq()}</article>
<aside class="related" aria-labelledby="related-title"><h2 id="related-title">Related DMC guides</h2>{links(related(row))}</aside></div>"""
            description = row["lead"].split(". ", 1)[0].rstrip(".") + "."
            if len(description) > 155:
                description = description[:151].rsplit(" ", 1)[0] + "…"
            write(path, render(page_name(row), row["tagline"], description, row["path"], body, row=row))
    rep = ROOT / "gsa/dmc-representation-india.html"
    write(rep, enrich_existing(rep.read_text(encoding="utf-8"), REPRESENTATION_PATH))
    categories = links([(label, "#" + anchor) for label, anchor in CATEGORY_IDS.items()])
    directory = "".join(
        f'<section id="{anchor}" class="dmc-directory"><h2>{escape(label)}</h2>'
        f'{links([(page_name(r), r["path"]) for r in GROUPED[label]])}</section>'
        for label, anchor in CATEGORY_IDS.items()
    )
    body = f"""<div class="wrap directory" id="directory"><p>Source a ground partner, plan destination services or scope a representation brief. Explore India’s domestic DMC markets and overseas programmes built for the Indian travel trade.</p>
<nav aria-label="DMC guide categories">{categories}</nav>{directory}</div>"""
    write(ROOT / HUB.strip("/") / "index.html",
          render(DIRECTORY_LABEL, "Find ground partners and scope destination representation",
                 "Compare destination management, ground services and DMC representation by market. Explore 100 destination and trade guides with Koonafa Global.",
                 HUB, body, directory=True))
    landing = ROOT / "DMC.html"
    document = landing.read_text(encoding="utf-8")
    if 'id="faq-heading"' in document and 'class="dmc-faq"' in document:
        assert f'href="{HUB}"' in document
    else:
        nav = link("Destinations & Trade Guides", HUB)
        if nav not in document:
            anchor = '<a href="#process">Approach</a>'
            assert document.count(anchor) == 1
            document = document.replace(anchor, anchor + nav)
        document = update_block(document, "DMC DESTINATION DIRECTORY",
            f'<section class="section dmc-existing-brief"><div class="wrap"><h2>India DMC Rep destinations and trade guides</h2><p>{link("Browse India DMC Rep destinations and trade guides", HUB)}</p></div></section>', '</main>')
    document = update_block(document, "DMC DESTINATION STYLES", navigation(), "</head>")
    write(landing, update_block(document, "DMC WHATSAPP WIDGET", widget("DMC representation"), "</body>"))
    sitemap = ROOT / "sitemap-dmc-destinations.xml"
    entries = "\n".join(f"  <url><loc>{HOST}{path}</loc></url>"
                        for path in [HUB, *[r["path"] for r in ROWS if not r["existing"]]])
    write(sitemap, '<?xml version="1.0" encoding="UTF-8"?>\n'
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + entries + "\n</urlset>\n")
    index = ROOT / "sitemap-index.xml"
    write(index, update_block(index.read_text(), "DMC DESTINATIONS SITEMAP",
          f"  <sitemap><loc>{HOST}/{sitemap.name}</loc></sitemap>", "</sitemapindex>"))

if __name__ == "__main__":
    from build_almaty_dmc import publish as publish_almaty
    from build_turkey_dmc import publish as publish_turkey
    from build_nepal_dmc import publish as publish_nepal
    from build_singapore_dmc import publish as publish_singapore
    from build_uk_dmc import publish as publish_uk
    from build_bali_dmc import publish as publish_bali
    from build_china_dmc import publish as publish_china
    from build_uae_dmc import publish as publish_uae
    from build_oman_dmc import publish as publish_oman
    from build_northeast_india_dmc import publish as publish_northeast
    from build_arunachal_dmc import publish as publish_arunachal

    build()
    publish_almaty()
    publish_turkey()
    publish_nepal()
    publish_singapore()
    publish_uk()
    publish_bali()
    publish_china()
    publish_uae()
    publish_oman()
    publish_northeast()
    publish_arunachal()
