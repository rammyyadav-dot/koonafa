"""Publish the 100-intent Koonafa growth library; reuse canonical owners."""
import csv
from html import escape as e
import json
import re
from pathlib import Path
from urllib.parse import quote
from collections import Counter

BASE = "https://www.koonafa.com"
LIBRARY = "/hospitality-marketing/"
HUBS = {
    "Hotel & Resort Marketing": ("/hotel-resort-marketing/", "/global/media/koonafa-global-beach.jpg", "Aerial view of a beachfront resort"),
    "Tourism & DMC Marketing": ("/tourism-dmc-marketing/", "/global/media/networking-1.webp", "Hospitality and travel trade networking"),
    "Representation & Sales": ("/representation-sales/", "/global/media/networking-3.webp", "Travel trade professionals meeting"),
    "Digital Performance": ("/digital-performance/", "/global/media/koonafa-global-beach.jpg", "Beachfront hospitality property"),
    "Brand, Content & Creative": ("/brand-content-creative/", "/hero-infinity-pool.png", "Resort infinity pool"),
    "Markets & Destinations": ("/markets-destinations/", "/palm-jumeirah.webp", "Dubai coastal destination"),
    "Segments & Niches": ("/segments-niches/", "/hero-beach-resort.png", "Beach resort"),
    "Insights & Pricing": ("/insights-pricing/", "/global/media/networking-5.webp", "Hospitality business networking"),
}
STYLE = '<link rel="stylesheet" href="/koonafa-brand-tokens.css"><link rel="stylesheet" href="/koonafa-growth.css">'
def path_for(root, url):
    return root / (url.strip("/") + "/index.html" if url.endswith("/") else url.strip("/") + ".html")

def load(root):
    rows=json.loads((root/"config/koonafa-growth-plan.json").read_text())
    details={}
    for line in (root/"config/koonafa-growth-deliverables.txt").read_text().splitlines():
        n,work,metric,inputs=line.split("|")
        details[int(n)]=(work,metric,inputs)
    assert len(rows)==len(details)==100
    for r in rows:
        r["work"],r["metric"],r["inputs"]=details[r["id"]]
        assert len(r["title"])<60 and len(r["tagline"].split())<12,r["id"]
    for field in ("keyword","url","title","tagline"):
        assert len({r[field].casefold() for r in rows})==100,field
    assert Counter(r["intent"] for r in rows)=={"Transactional":29,"Commercial":67,"Informational":4}
    return rows

def wa(subject):
    return "https://wa.me/919172712982?text="+quote("Hi Koonafa Global, I would like to discuss "+subject+".")
def actions(r):
    return f'<div class="kg-growth-actions"><a class="kg-growth-btn" href="#growth-enquiry">{e(r["cta"])}</a><a class="kg-growth-btn secondary" href="{wa(r["keyword"])}">WhatsApp enquiry</a></div>'
def categories(current=""):
    return '<div class="kg-growth-categories" aria-label="Explore marketing services">'+''.join(f'<a href="{url}"'+(' aria-current="page"' if current==url else '')+f'>{e(name)}</a>' for name,(url,_,_) in HUBS.items())+'</div>'
def breadcrumbs(items):
    return '<nav class="kg-growth-breadcrumb" aria-label="Breadcrumb"><a href="/global">Home</a> / <a href="'+LIBRARY+'">Hospitality marketing</a>'+''.join(f' / <a href="{u}">{e(n)}</a>' if u else f' / <span aria-current="page">{e(n)}</span>' for n,u in items)+'</nav>'
def schema(title,url,desc,hub=None,service=False):
    crumbs=[("Home","/global"),("Hospitality marketing",LIBRARY)]
    if hub: crumbs.append((hub,HUBS[hub][0]))
    if url != crumbs[-1][1]: crumbs.append((title,url))
    graph=[{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":n,"item":BASE+u} for i,(n,u) in enumerate(crumbs)]}]
    if service: graph.append({"@type":"Service","name":title,"description":desc,"url":BASE+url,"provider":{"@type":"Organization","name":"Koonafa Global","url":BASE+"/global"}})
    else: graph.append({"@type":"WebPage","name":title,"description":desc,"url":BASE+url})
    return json.dumps({"@context":"https://schema.org","@graph":graph},ensure_ascii=False).replace("<","\\u003c")
def shell(title,url,desc,body,hub=None,service=False):
    img=HUBS[hub][1] if hub else "/global/media/koonafa-global-beach.jpg"
    canonical=BASE+url
    return f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc,quote=True)}"><meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{canonical}">
<meta property="og:type" content="website"><meta property="og:title" content="{e(title,quote=True)}"><meta property="og:description" content="{e(desc,quote=True)}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{BASE+img}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title,quote=True)}"><meta name="twitter:description" content="{e(desc,quote=True)}"><meta name="twitter:image" content="{BASE+img}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">{STYLE}<link rel="stylesheet" href="/site-accessibility.css"><script defer src="/koonafa-growth.js"></script><script type="application/ld+json">{schema(title,url,desc,hub,service)}</script></head>
<body class="kg-growth"><a class="kg-growth-skip" href="#main">Skip to content</a><main id="main" tabindex="-1">{body}</main>
<footer class="kg-growth-footer"><div class="kg-growth-wrap"><h2>KOONAFA</h2><p>A Global Hospitality &amp; Tourism Marketing &amp; Representation Company</p><p><a href="/global">Koonafa Global</a> · <a href="{LIBRARY}">Marketing services</a> · <a href="/About">About</a> · <a href="mailto:hello@koonafa.com">Contact</a></p></div></footer>
<div class="kg-growth-mobile-cta"><a class="kg-growth-btn secondary" href="tel:+919172712982">Call</a><a class="kg-growth-btn" href="{wa(title)}">WhatsApp</a></div></body></html>'''
def card(r):
    return f'<article class="kg-growth-card"><p class="kg-growth-kicker">{e(r["format"])}</p><h3>{e(r["title"])}</h3><p>{e(r["tagline"])}</p><a href="{r["url"]}">Explore {e(r["keyword"])} →</a></article>'
def extra(r):
    n=r["id"]
    if n==92:
        return '''<h2>Budget calculator</h2><p>Enter a projected annual revenue and a planned marketing percentage. This is a scenario, not a recommended budget or benchmark.</p><form id="growth-budget"><label>Projected annual revenue (your currency)<input name="revenue" type="number" min="0" step="any" value="1000000" required></label><label>Planned marketing share (%)<input name="ratio" type="number" min="0" max="100" step=".1" value="5" required></label><button class="kg-growth-btn" type="submit">Calculate monthly budget</button><output aria-live="polite" id="growth-budget-result">4,166.67 per month</output></form>'''
    if n==98:
        return '<h2>Download the planning worksheet</h2><p>Adapt the editable CSV to your hotel’s annual goals. Add rows for each campaign, market and month.</p><a class="kg-growth-btn" href="/hotel-marketing-plan-template.csv" download>Download CSV template</a>'
    if n==94:
        return '<h2>Compare operating models</h2><ul><li><strong>In-house:</strong> direct control and daily property access; budget for recruitment, training, tools and backup.</li><li><strong>Agency:</strong> flexible specialist coverage; agree deliverables, data ownership, communication and exclusions.</li><li><strong>Hybrid:</strong> local operations plus external channel specialists; define responsibilities to avoid duplication.</li></ul>'
    if n==95:
        return '<h2>Choose the right distribution model</h2><ul><li><strong>OTA:</strong> online retail distribution; assess commissions, reach and rate rules.</li><li><strong>Representation:</strong> relationship-led account development; evaluate territory, mandate and production.</li><li><strong>GSA:</strong> formal sales agent appointment with agreed scope, authority and commercial terms.</li></ul>'
    if n==93:
        return '<h2>12 questions for a prospective agency</h2><ol>'+''.join('<li>'+e(q)+'</li>' for q in ["What hotel experience can you verify?","Which markets are in scope?","What is the baseline?","Who owns campaign accounts?","How are bookings attributed?","How are cancellations treated?","What is included in fees?","Who owns creative rights?","Who approves offers?","What are reporting intervals?","How are conflicts handled?","What are pilot and exit terms?"])+'</ol>'
    if n==100:
        return '<h2>KPI definitions</h2><ul><li>RevPAR = room revenue ÷ available room nights.</li><li>Direct share = direct bookings ÷ total bookings.</li><li>CAC = acquisition spend ÷ acquired customers.</li><li>ROAS = attributed revenue ÷ advertising spend. Use realised revenue when available.</li></ul>'
    if n==29:
        return '<h2>Engagement options</h2><div class="kg-growth-grid"><div class="kg-growth-card"><h3>Discovery audit</h3><p>Review strategy, channel baseline and opportunity.</p></div><div class="kg-growth-card"><h3>Project scope</h3><p>Agree one workstream and deliverable schedule.</p></div><div class="kg-growth-card"><h3>Managed programme</h3><p>Define ongoing delivery, fees and reporting cadence.</p></div></div><p>Pricing is scoped to the brief. Media, production and third-party costs are quoted separately where applicable.</p>'
    if n==96:
        return '<h2>Evidence and references</h2><p>Review <a href="/case-studies">Koonafa case studies</a> and ask for relevant approved hospitality examples before appointing a partner. No results are guaranteed.</p>'
    return ""
def content(r,rows,existing=False):
    linked={p["id"]:p for p in rows}
    related=[linked[n] for n in r["related"] if n in linked and n!=r["id"]]
    related=[p for p in related if p["url"]!=r["url"]][:3]
    intro=e(r["intro"])
    specific=e(r["work"])
    metric=e(r["metric"])
    inputs=e(r["inputs"])
    qas=[
        ("What does the engagement cover?",r["work"]),
        ("How will performance be evaluated?",r["metric"]+". Baselines and reporting intervals are agreed before delivery."),
        ("What should we prepare for the first discussion?",r["inputs"]+". We use the brief to confirm fit, scope and next steps."),
        ("How are costs and timing agreed?","Scope, market coverage, dependencies and third-party costs are confirmed in a proposal before any commitment. Results depend on the available data, assets, demand and execution."),
    ]
    faq=''.join(f'<details class="kg-growth-question"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q,a in qas)
    form=f'''<div class="kg-growth-aside" id="growth-enquiry"><p class="kg-growth-kicker">Request a tailored scope</p><h2>Discuss your brief</h2><p>Tell us about your business and the outcome you want to achieve.</p><form data-growth-enquiry data-topic="{e(r["keyword"],quote=True)}"><label>Business name<input name="business" required autocomplete="organization"></label><label>Work email<input type="email" name="email" required autocomplete="email"></label><label>Market or destination<input name="market" required></label><label>Commercial objective<textarea name="objective" rows="3" required></textarea></label><button type="submit" class="kg-growth-btn">Prepare WhatsApp enquiry</button><p><small>Opens an editable WhatsApp draft; nothing is sent automatically.</small></p></form><a href="mailto:hello@koonafa.com?subject={quote(r["title"])}">Prefer email? hello@koonafa.com</a></div>'''
    return f'''<section class="kg-growth-panel" aria-label="{e(r["keyword"],quote=True)} planning brief"><p class="kg-growth-kicker">{e(r["hub"])}</p><h2>{e(r["title"]) if existing else "A commercially focused scope"}</h2>{f'<p class="kg-growth-tagline">{e(r["tagline"])}</p>' if existing else ''}
<div class="kg-growth-main-grid"><div><p>{intro}</p><h3>What to prioritise</h3><p>{specific}</p><h3>Measure what matters</h3><p>{metric}. Agree a baseline, data source and accountable owner before launch.</p><h3>How we approach the work</h3><ol class="kg-growth-steps"><li><strong>Discover:</strong> Review {inputs[0].lower()+inputs[1:]}.</li><li><strong>Scope:</strong> Agree the target audience, workstream, timeline and reporting definitions.</li><li><strong>Deliver:</strong> Launch the approved activities within the agreed operational constraints.</li><li><strong>Review:</strong> Evaluate {metric[0].lower()+metric[1:]} and agree the next actions.</li></ol><h3>What to share with Koonafa</h3><p>{inputs}. Provide approved supporting material where available.</p>{extra(r)}<h2>Frequently asked questions</h2>{faq}</div>{form}</div><div class="kg-growth-section"><h2>Related services and insights</h2><div class="kg-growth-grid">{''.join(card(p) for p in related)}<article class="kg-growth-card"><h3>{e(r["hub"])}</h3><a href="{HUBS[r["hub"]][0]}">Browse the full collection →</a></article></div></div></section>'''
def new_page(r,rows):
    hub,photo,alt=HUBS[r["hub"]]
    body=f'''<div class="kg-growth-wrap">{breadcrumbs([(r["hub"],hub),(r["keyword"],None)])}<section class="kg-growth-hero"><div><p class="kg-growth-kicker">{e(r["hub"])}</p><h1>{e(r["title"])}</h1><p class="kg-growth-tagline">{e(r["tagline"])}</p><p>{e(r["description"])}</p>{actions(r)}</div><img src="{photo}" alt="{e(alt)}" width="900" height="560" fetchpriority="high"></section>{categories(hub)}</div>{content(r,rows)}'''
    return shell(r["title"],r["url"],r["description"],body,r["hub"],r["format"] in {"Service Page","Location Page","Pricing Page"})
def hub_page(name,rows):
    url,photo,alt=HUBS[name]
    desc=f"Explore Koonafa {name.lower()} services, commercial planning and practical buyer resources. Find the right scope for your business."
    body=f'<div class="kg-growth-wrap">{breadcrumbs([(name,None)])}<section class="kg-growth-hero"><div><p class="kg-growth-kicker">Explore our services</p><h1>{e(name)}</h1><p>{e(desc)}</p><a class="kg-growth-btn" href="{wa(name)}">Discuss your requirements</a></div><img src="{photo}" alt="{e(alt)}" width="900" height="560" fetchpriority="high"></section>{categories(url)}<section class="kg-growth-section"><h2>Services and buyer resources</h2><div class="kg-growth-grid">{"".join(card(r) for r in rows if r["hub"]==name)}</div></section></div>'
    return shell(name+" | Koonafa Global",url,desc,body,name)
def library_page(rows):
    desc="Discover hospitality marketing, travel trade representation, digital growth and destination expertise from Koonafa Global."
    body=f'<div class="kg-growth-wrap">{breadcrumbs([])}<section class="kg-growth-hero"><div><p class="kg-growth-kicker">Koonafa Global</p><h1>Hospitality &amp; tourism marketing</h1><p class="kg-growth-tagline">Demand. Distribution. Representation.</p><p>{e(desc)}</p><a class="kg-growth-btn" href="{wa("hospitality growth")}">Discuss your growth brief</a></div><img src="/global/media/koonafa-global-beach.jpg" alt="Beachfront resort beside turquoise water" width="804" height="826" fetchpriority="high"></section><section class="kg-growth-section"><h2>Explore our expertise</h2><div class="kg-growth-grid">'
    for name,(url,pic,alt) in HUBS.items():
        body+=f'<article class="kg-growth-card"><img src="{pic}" alt="{e(alt)}" width="480" height="180" loading="lazy"><h3>{e(name)}</h3><p>{sum(r["hub"]==name for r in rows)} services and buyer resources</p><a href="{url}">Explore collection →</a></article>'
    body+='</div></section><section class="kg-growth-section"><h2>Popular ways to work with us</h2><div class="kg-growth-grid">'+''.join(card(r) for r in rows[:6])+'</div></section></div>'
    return shell("Hospitality & Tourism Marketing | Koonafa Global",LIBRARY,desc,body)
def write_page(output,url,html,transform):
    path=path_for(output,url)
    if path.exists(): raise ValueError("Unexpected existing route: "+url)
    path.parent.mkdir(parents=True,exist_ok=True)
    result,status=transform(html,str(path.relative_to(output)))
    assert status=="inner"
    path.write_text(result)
def add_existing(output,r,rows):
    path=path_for(output,r["url"])
    assert path.exists(),r["url"]
    html=path.read_text()
    assert 'name="canonical-new"' not in html
    # Retain existing article, title and canonical—not a second indexable version.
    if STYLE not in html: html=html.replace("</head>",STYLE+'<script defer src="/koonafa-growth.js"></script></head>',1)
    panel=content(r,rows,True)
    anchor="</main>" if "</main>" in html else "</body>"
    html=html.replace(anchor,panel+anchor,1)
    path.write_text(html)
def build_growth(root,output,transform):
    rows=load(root)
    write_page(output,LIBRARY,library_page(rows),transform)
    for name,(url,_,_) in HUBS.items(): write_page(output,url,hub_page(name,rows),transform)
    for r in rows:
        if r["reuse"]: add_existing(output,r,rows)
        else: write_page(output,r["url"],new_page(r,rows),transform)
    (output/"hotel-marketing-plan-template.csv").write_text("Month,Objective,Audience,Channel,Campaign,Planned cost,Owner,KPI,Actual result,Next action\nJanuary,,,,,,,,,\nFebruary,,,,,,,,,\nMarch,,,,,,,,,\n")
    # Only the new canonical URLs are listed: earlier sitemaps retain existing owners.
    routes=[LIBRARY]+[v[0] for v in HUBS.values()]+[r["url"] for r in rows if not r["reuse"]]
    name="sitemap-koonafa-growth.xml"
    (output/name).write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{BASE+url}</loc></url>\n' for url in routes)+'</urlset>\n')
    index=output/"sitemap-index.xml"
    assert name not in index.read_text()
    index.write_text(index.read_text().replace("</sitemapindex>",f"  <sitemap><loc>{BASE}/{name}</loc></sitemap>\n</sitemapindex>",1))
    print(f"Koonafa growth library: 100 intents, {len(routes)-9} new pages, 28 existing owners, 8 hubs and directory")
