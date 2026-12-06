"""Publish the hospitality marketing cluster using the site's shared page styles."""
import csv
from html import escape
import json
import re
from urllib.parse import quote

BASE = "https://www.koonafa.com"
HOSTS = (
    "/global/UAE/dubai/services/hotels-resorts/",
    "/global/UAE/dubai/services/culinary/",
    "/gsa/",
    "/global/destination-marketing/",
    "/global/mice-dmc/",
)
GROUPS = ("Hotel & Hospitality Marketing", "Restaurant & F&B Marketing",
          "Hotel Sales & GSA Representation", "Tourism & Destination Marketing", "Exhibitions & MICE Marketing")
CSS = '<link rel="stylesheet" href="/abu-dhabi-events.css">\n'
SOURCES = {
    6: ("Google Business Profile guidance", "https://support.google.com/business/answer/7091"),
    24: ("Google Business Profile guidance", "https://support.google.com/business/answer/7091"),
    7: ("Google Hotel Ads documentation", "https://support.google.com/hotelprices/answer/9238461"),
    83: ("Arabian Travel Market", "https://www.wtm.com/atm/en-gb.html"),
    92: ("Gulfood organiser", "https://www.gulfood.com/"),
}
ARTICLE = """
<section class="ad-event-brief" aria-label="Restaurant marketing buyer guide">
<h2>Restaurant marketing that starts with covers and orders</h2>
<p>Choose a restaurant marketing agency in Dubai by asking how it will connect discovery to a reservation, a visit or a direct order. A weekday specialty café, a DIFC fine-dining room and a cloud kitchen need different success criteria. Start with a baseline for the service window and unit economics you want to improve.</p>
<h3>F&amp;B specialists and generalist agencies</h3>
<p>An F&amp;B specialist should recognise how seating, kitchen throughput, food cost and delivery commissions affect a campaign. A generalist can suit a wider brand or production brief when its team can show relevant outlet experience. Ask both to explain what they would measure from a booking click through to fulfilment.</p>
<h2>Core services to compare</h2>
<h3>Local SEO and Google Business Profile</h3>
<p>Check that each branch has accurate hours, location, menu details and a usable reservation link. Track the actions guests actually take. Google describes relevance, distance and prominence as primary local ranking factors. <a href="https://support.google.com/business/answer/7091">Google Business Profile guidance</a></p>
<h3>Food photography, video and social content</h3>
<p>Plan images around the decisions diners make. Menu thumbnails show what they can order, venue shots set expectations, and short video can show the service experience. Agree on a shot list, rights and production windows around kitchen and floor schedules.</p>
<h3>Paid media and delivery app growth</h3>
<p>Separate reservation campaigns from delivery campaigns so the outcomes are comparable across periods. Compare booked covers, completed orders and net contribution. Confirm who controls accounts and who can change availability or offers when demand spikes.</p>
<h2>Dubai agency landscape</h2>
<p>Koonafa Global approaches restaurant demand through hospitality marketing and travel trade representation. That can suit hotel outlets and destination dining businesses that want to reach local guests as well as concierges, travel partners or group buyers.</p>
<ul>
<li><a href="https://upscalemedia.ae/about-us-marketing-dubai-team/">Upscale Media</a> describes its team as focused on restaurants, cafés and other F&amp;B businesses.</li>
<li><a href="https://www.poweredbydonut.com/">Donut Media</a> lists restaurant content, branding and delivery-menu optimisation among its services.</li>
<li>A full-service agency can be worth including when the commercial brief extends beyond restaurant marketing. Request comparable scope and verified case studies from every supplier.</li>
</ul>
<h2>Questions to ask before signing a retainer</h2>
<ul><li>Who owns the ad accounts, raw assets and conversion reporting?</li><li>Which fees cover filming, media, creators and attribution setup?</li><li>Who updates offers, hours and reservation availability across branches?</li><li>What would make a pilot successful, and when will you review it?</li></ul>
<h2>Discuss your Dubai restaurant brief</h2>
<p>Share your outlet format, location and priority service window with Koonafa. Start with one measurable objective and flag any constraints on reservations, production or delivery.</p>
</section>"""


def read_plan(root):
    with (root/"config/hospitality-marketing-plan.tsv").open() as f:
        rows = list(csv.DictReader(f, delimiter="\t"))
    assert len(rows) == 100
    for r in rows:
        r["id"] = int(r["id"])
        r["group"] = (r["id"]-1)//20
        assert len(r["title"]) < 60 and len(r["tagline"].split()) < 12, r["id"]
    for key in ("keyword","route","title","tagline"):
        assert len({r[key].casefold() for r in rows}) == 100,key
    return rows


def page_path(output, route):
    return output / route.strip("/") / "index.html"


def link(r):
    return f'<li><a href="{escape(r["route"],quote=True)}">{escape(r["title"])}</a></li>'


def panel(r, rows):
    mail = "mailto:hello@koonafa.com?subject="+quote(r["title"])
    label, url = SOURCES.get(r["id"], ("",""))
    reference = f'<p><a href="{url}">{escape(label)}</a></p>' if url else ""
    related = sorted((p for p in rows if p["group"]==r["group"] and p["id"]!=r["id"]),
                     key=lambda p:abs(p["id"]-r["id"]))[:4]
    return f'''<div class="ad-event-shell">{ARTICLE if r["id"]==21 else ""}
<section class="ad-event-brief" aria-label="Commercial planning brief">
<h2>Plan the work</h2><p>{escape(r["decision"])}</p>
<h2>What to verify</h2><p>{escape(r["verify"])}</p>
<h2>What to share with Koonafa</h2><p>{escape(r["brief"])}</p>{reference}
<div class="ad-event-actions"><a class="ad-event-button" href="{mail}">Discuss your brief</a></div>
</section>
<section class="ad-event-related"><h2>Related {GROUPS[r["group"]]}</h2><ul>{''.join(map(link,related))}</ul></section>
</div>'''


def page_html(r, rows):
    title = escape(r["title"])
    canonical = BASE+r["route"]
    market = GROUPS[r["group"]]
    parent = HOSTS[r["group"]]
    desc = escape(r["decision"][:155],quote=True)
    graph = json.dumps({"@context":"https://schema.org","@type":"BreadcrumbList","itemListElement":[
        {"@type":"ListItem","position":1,"name":market,"item":BASE+parent},
        {"@type":"ListItem","position":2,"name":r["title"],"item":canonical},
    ]}).replace("<",chr(92)+"u003c")
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title><meta name="description" content="{desc}"><link rel="canonical" href="{canonical}">
<meta property="og:type" content="website"><meta property="og:title" content="{title}"><meta property="og:url" content="{canonical}">
{CSS}<script type="application/ld+json">{graph}</script></head>
<body class="ad-event-page"><a class="ad-event-skip" href="#main">Skip to content</a><main id="main">
<section class="ad-event-hero"><div class="ad-event-shell">
<div role="navigation" aria-label="Breadcrumb"><a href="{parent}">{market}</a></div>
<h1>{title}</h1><p>{escape(r["tagline"])}</p></div></section>
{panel(r,rows)}</main>
<footer class="ad-event-footer"><div class="ad-event-shell"><a href="/global">KOONAFA</a><a href="{parent}">{market}</a><a href="mailto:hello@koonafa.com">Contact</a></div></footer>
</body></html>'''


def existing_content(path, block, title=None, tagline=None):
    html=path.read_text()
    assert "</main>" in html or "</body>" in html, path
    if CSS.strip() not in html:
        html=html.replace("</head>",CSS+"</head>",1)
    if title:
        html=re.sub(r"<title>[^<]*</title>",lambda _:f"<title>{escape(title)}</title>",html,count=1)
        html=re.sub(r'(<meta\s+property="og:title"\s+content=")[^"]*(")', lambda m:m[1]+escape(title,quote=True)+m[2],html,count=1)
        if title == "Restaurant Marketing Agency Dubai":
            html=re.sub(r"(<h1[^>]*>).*?(</h1>)",lambda m:m[1]+escape(title)+m[2],html,count=1,flags=re.S)
        html=html.replace("</h1>",f"</h1><p>{escape(tagline)}</p>",1)
    anchor="</main>" if "</main>" in html else "</body>"
    path.write_text(html.replace(anchor,block+"\n"+anchor,1))


def build_hospitality(root, output, transform):
    rows=read_plan(root)
    new=[]
    for r in rows:
        path=page_path(output,r["route"])
        if r["ownership"]=="Existing":
            existing_content(path,panel(r,rows),r["title"],r["tagline"])
            continue
        if path.exists():
            raise ValueError(f'Existing hospitality URL must be audited: {r["route"]}')
        path.parent.mkdir(parents=True,exist_ok=True)
        rendered, status=transform(page_html(r,rows),str(path.relative_to(output)))
        assert status=="inner"
        path.write_text(rendered)
        new.append(r["route"])
    for i,(route,group) in enumerate(zip(HOSTS,GROUPS)):
        library=f'<aside id="hospitality-marketing-library-{i}" class="ad-event-shell ad-event-related" aria-labelledby="hospitality-library-title-{i}"><h2 id="hospitality-library-title-{i}">{group} Library</h2><ul>'+''.join(link(r) for r in rows if r["group"]==i and r["route"]!=route)+'</ul></aside>'
        existing_content(page_path(output,route),library)
    index=output/"sitemap-index.xml"
    name="sitemap-hospitality-marketing.xml"
    assert name not in index.read_text()
    index.write_text(index.read_text().replace("</sitemapindex>",f"  <sitemap><loc>{BASE}/{name}</loc></sitemap>\n</sitemapindex>",1))
    (output/name).write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+
        ''.join(f"<url><loc>{BASE}{route}</loc></url>\n" for route in new)+"</urlset>\n")
    print(f"Hospitality marketing: {len(rows)} intents ({len(new)} new URLs, {len(rows)-len(new)} existing)")
