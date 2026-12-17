"""Publish UAE event-management matrix without replacing canonical DMC owners."""
import csv, json, re
from collections import Counter
from html import escape as e
from pathlib import Path
from urllib.parse import quote
BASE="https://www.koonafa.com"
HUB="/global/UAE/events/"
ASSETS='<link rel="stylesheet" href="/koonafa-brand-tokens.css"><link rel="stylesheet" href="/uae-event-pages.css"><script defer src="/uae-event-pages.js"></script>'
FONTS='<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin><link href="https://fonts.googleapis.com/css2?family=Cormorant+Garamond:wght@400;500;600&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap" rel="stylesheet">'
HOME_IMG="/global/media/networking-1.webp"
def read(root,name):
    with (root/"config"/name).open() as f: return list(csv.DictReader(f,delimiter="\t"))
def load(root):
    rows=read(root,"uae-city-events.tsv")
    cities={r["city"]:r for r in read(root,"uae-event-city-context.tsv")}
    services={r["service"]:r for r in read(root,"uae-event-service-context.tsv")}
    for r in rows:
        r["id"]=int(r["id"]);r["loc"]=cities[r["city"]];r["offer"]=services[r["service"]]
        r["heading"]=r["title"].split(" | ")[0]
        assert len(r["title"])<60 and len(r["tagline"].split())<12
    assert len(rows)==100 and len({r["url"] for r in rows})==len({r["keyword"] for r in rows})==100
    return rows,cities,services
def city_url(city):return HUB+("country" if city=="uae" else city.replace(" ","-"))+"/"
def wa(subject):return "https://wa.me/919172712982?text="+quote("Hi Koonafa Global, I would like to discuss "+subject+".")
def path_for(root,url):return root/url.strip("/")/"index.html"
def crumb(items):
    return '<nav class="kg-event-breadcrumb" aria-label="Breadcrumb"><a href="/">Home</a> / <a href="/global/UAE/">UAE</a>'+''.join(f' / <a href="{url}">{e(label)}</a>' if url else f' / <span aria-current="page">{e(label)}</span>' for label,url in items)+'</nav>'
def meta_graph(title,url,desc,photo,crumbs,service=None,city=None):
    graph=[{"@type":"BreadcrumbList","itemListElement":[{"@type":"ListItem","position":i+1,"name":label,"item":BASE+route} for i,(label,route) in enumerate([("Home","/"),("UAE","/global/UAE/")]+crumbs)]}]
    graph.append({"@type":"Service" if service else ("CollectionPage" if url==HUB or url.count("/") == HUB.count("/")+1 else "WebPage"),"name":title,"url":BASE+url,"description":desc,"image":BASE+photo,**({"serviceType":service,"provider":{"@type":"Organization","name":"Koonafa Global","url":BASE+"/global"},"areaServed":{"@type":"Place","name":city if city=="UAE" else city+", UAE"}} if service else {})})
    return json.dumps({"@context":"https://schema.org","@graph":graph},ensure_ascii=False).replace('<','\\u003c')
def shell(title,url,desc,photo,crumbs,body,service=None,city=None):
    can=BASE+url
    return f'''<!doctype html><html lang="en-AE"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc,quote=True)}"><meta name="robots" content="index,follow,max-image-preview:large"><link rel="canonical" href="{can}"><link rel="icon" href="/favicon.svg">
<meta property="og:type" content="website"><meta property="og:title" content="{e(title,quote=True)}"><meta property="og:description" content="{e(desc,quote=True)}"><meta property="og:url" content="{can}"><meta property="og:image" content="{BASE+photo}">
<meta name="twitter:card" content="summary_large_image"><meta name="twitter:title" content="{e(title,quote=True)}"><meta name="twitter:description" content="{e(desc,quote=True)}"><meta name="twitter:image" content="{BASE+photo}">{FONTS}{ASSETS}<link rel="stylesheet" href="/site-accessibility.css"><script type="application/ld+json">{meta_graph(title,url,desc,photo,crumbs,service,city)}</script></head>
<body class="kg-events kg-uae-events"><a class="kg-event-skip" href="#main">Skip to content</a><main id="main" tabindex="-1">{body}</main><footer class="kg-event-footer"><div class="kg-event-wrap"><h2>KOONAFA</h2><p>Global Hospitality &amp; Tourism Marketing &amp; Representation</p><p><a href="/global/UAE/">UAE</a> · <a href="{HUB}">UAE Events</a> · <a href="/global/UAE/dubai/services/dmc-tmc/">Destination management</a> · <a href="mailto:hello@koonafa.com">Contact</a></p></div></footer><div class="kg-event-mobile"><a class="kg-event-action secondary" href="tel:+919172712982">Call</a><a class="kg-event-action" href="{wa(title)}">WhatsApp enquiry</a></div></body></html>'''
def photo_markup(photo,alt,hero=False):
    # Source assets are already licensed/maintained in the site; use known responsive variants where available.
    variants={"/india/media/events-hero-1600.webp":"/india/media/events-hero-640.webp","/india/media/events-detail-1080.webp":"/india/media/events-detail-640.webp","/gsa/media/conference-1280.webp":"/gsa/media/conference-640.webp","/gsa/media/mumbai-1280.webp":"/gsa/media/mumbai-640.webp","/gsa/media/delhi-ncr-1280.webp":"/gsa/media/delhi-ncr-640.webp","/gsa/media/hyderabad-1280.webp":"/gsa/media/hyderabad-640.webp","/gsa/media/bengaluru-1280.webp":"/gsa/media/bengaluru-640.webp"}
    srcset=f' srcset="{variants[photo]} 640w, {photo} {photo.rsplit("-",1)[-1].split(".")[0]}w" sizes="(max-width:760px) 100vw, {("55vw" if hero else "33vw")}"' if photo in variants else ""
    return f'<img src="{photo}"{srcset} alt="{e(alt,quote=True)}" width="900" height="560" '+('fetchpriority="high"' if hero else 'loading="lazy" decoding="async"')+'>'
def hero(eyebrow,title,tagline,desc,photo,alt,subject,cta="#event-enquiry",cta_label="Request a tailored proposal"):
    return f'<section class="kg-event-hero"><div><p class="kg-event-kicker">{e(eyebrow)}</p><h1>{e(title)}</h1><p class="kg-event-tagline">{e(tagline)}</p><p>{e(desc)}</p><div class="kg-event-actions"><a class="kg-event-action" href="{cta}">{e(cta_label)}</a><a class="kg-event-action secondary" href="{wa(subject)}">Discuss on WhatsApp</a></div></div><figure>{photo_markup(photo,alt,True)}<figcaption>{e(alt)} · Illustrative imagery, not a confirmed project or venue.</figcaption></figure></section>'
def card(r):
    s=r["offer"];return f'<article class="kg-event-card" data-event-card data-search="{e(r["keyword"]+" "+r["display"]+" "+r["heading"],quote=True)}" data-group="{e(s["group"],quote=True)}">{photo_markup(s["photo"],s["alt"])}<div class="kg-event-card-body"><p class="kg-event-kicker">{e(r["display"])} · {e(s["group"])}</p><h3>{e(r["heading"])}</h3><p>{e(r["tagline"])}</p><a href="{r["url"]}">Explore service →</a></div></article>'
def form(r):
    return f'''<aside class="kg-event-brief" id="event-enquiry"><p class="kg-event-kicker">Request a proposal</p><h2>Tell us about your event</h2><p>{e(r["display"])} · {e(r["offer"]["group"])}</p><form data-event-enquiry data-city="{e(r["display"],quote=True)}" data-service="{e(r["keyword"],quote=True)}"><label>Event date or month<input name="dates" placeholder="e.g. March 2027" maxlength="80" required></label><label>Estimated guests<input name="guests" type="number" min="1" max="1000000" inputmode="numeric" required></label><label>Event brief<textarea name="brief" rows="4" maxlength="1500" placeholder="Venue type, duration, budget range and service requirements" required></textarea></label><button type="submit" class="kg-event-action">Prepare WhatsApp enquiry</button><small>Opens an editable WhatsApp message. Nothing is sent automatically.</small></form><p><a href="{wa(r["keyword"])}">Open a WhatsApp inquiry directly</a> · <a href="mailto:hello@koonafa.com?subject={quote(r["heading"])}">Email Koonafa</a></p></aside>'''
def detail(r,rows,reused=False):
    s,c=r["offer"],r["loc"]; city=r["display"]
    related=[x for x in rows if x["id"]!=r["id"] and x["city"]==r["city"]][:3]
    if len(related)<3:related += [x for x in rows if x["id"]!=r["id"] and x["city"]!=r["city"] and x["service"]==r["service"]][:3-len(related)]
    qas=[(f"What can I include in a {city} {s['group'].lower()} proposal?",s["lead"]+" We agree the exact deliverables and supplier responsibilities before confirming."),
         (f"How is {r['service']} pricing in {city} calculated?",s["cost"]+" Pricing is bespoke; submit your dates, group size and priorities for an itemised scope."),
         ("Can Koonafa suggest venues and supplier options?",c["context"]+" Options are subject to availability, suitability and independent venue approval; no venue partnership is implied."),
         ("How do we start planning?",s["priority"]+" Share an event brief and agree milestones and responsibilities before a booking is made.")]
    deliverables="".join(f"<li>{e(item)}</li>" for item in s["deliverables"].split(";"))
    faqs="".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q,a in qas)
    return f'''<section class="kg-event-panel" aria-label="{e(r["keyword"],quote=True)} planning brief"><p class="kg-event-kicker">{e(s["group"])} · {e(city)}</p><h2>{e(r["heading"]) if reused else "Plan the experience, not just the venue."}</h2>{f'<p class="kg-event-tagline">{e(r["tagline"])}</p>' if reused else ""}
<div class="kg-event-detail"><div><p>{e(s["lead"])}</p><h3>What we can scope</h3><ul class="kg-event-scope">{deliverables}</ul><h3>Planning in {e(city)}</h3><p>{e(c["context"])}</p><p>{e(c["considerations"])}</p><figure style="margin:24px 0"><div style="overflow:hidden;max-height:310px">{photo_markup(c["photo"],c["alt"])}</div><figcaption style="font-size:12px;color:var(--kg-muted)">{e(c["alt"])}. Illustrative destination or event imagery.</figcaption></figure>{('<p><a href="https://www.dubaidet.gov.ae/en/our-services/apply-for-an-event-permit">Official Dubai DET event permit guidance</a> · <a href="https://www.dubaidet.gov.ae/en/our-services/apply-to-sell-event-tickets">Ticketing requirements</a></p>' if r['id']==82 else '')}<h3>Commercial priorities</h3><p>{e(s["priority"])}</p><h3>What determines your quote?</h3><p>{e(s["cost"])} We confirm a proposal's inclusions, exclusions, supplier terms and availability before commitment.</p></div>{form(r)}</div>
<h2>{"How to compare options" if r["intent"] != "Transactional" else "From brief to delivery"}</h2><ol class="kg-event-steps"><li><strong>1. Define</strong>Agree audience, dates, event objective, budget and required services.</li><li><strong>2. Plan</strong>Compare viable options, timing, supplier terms and fallback arrangements.</li><li><strong>3. Coordinate</strong>Confirm the run of show, approvals, responsibilities and guest communications.</li><li><strong>4. Deliver</strong>Execute the agreed scope and review the outcomes and follow-up.</li></ol>
<section class="kg-event-sec kg-event-faq"><h2>Frequently asked questions</h2>{faqs}</section><section class="kg-event-sec"><h2>Related event services</h2><div class="kg-event-grid">{''.join(card(x) for x in related)}</div><p><a href="{city_url(r["city"])}">See all services in {e(city)}</a> · <a href="{HUB}">UAE events directory</a></p></section></section>'''
def page(r,rows):
    s,c=r["offer"],r["loc"]
    desc=f'{r["heading"]} with Koonafa Global. {r["tagline"]} Request a tailored event proposal.'
    if len(desc)>160:desc=f'{r["heading"]}. Venue, logistics and event planning tailored to your brief. Request a proposal from Koonafa Global.'
    crumbs=[("UAE Events",HUB),(r["display"],city_url(r["city"])),(r["heading"],r["url"])]
    body=f'<div class="kg-event-wrap">{crumb([("UAE Events",HUB),(r["display"],city_url(r["city"])),(r["heading"],None)])}{hero(s["group"]+" · "+r["display"],r["heading"],r["tagline"],f'Plan {r["service"]} requirements around your dates, audience and {r["display"]} destination.',s["photo"],s["alt"],r["keyword"])}<nav class="kg-event-nav" aria-label="Event navigation"><a href="{HUB}">All UAE events</a><a href="{city_url(r["city"])}">{e(r["display"])} services</a><a href="/global/UAE/dubai/services/dmc-tmc/">UAE DMC services</a><a href="#event-enquiry">Enquire now</a></nav></div>{detail(r,rows)}'
    return shell(r["title"],r["url"],desc,s["photo"],crumbs,body,r["service"] if r["intent"]=="Transactional" else None,r["display"])
def controls(groups,placeholder):
    return '<div class="kg-event-filter" data-event-filter><label>Search services<input type="search" placeholder="'+e(placeholder,quote=True)+'"></label><label>Service type<select><option value="">All service types</option>'+''.join(f'<option>{e(g)}</option>' for g in sorted(groups))+'</select></label></div><p data-event-count aria-live="polite"></p>'
def city_page(city,rows,c):
    group=[r for r in rows if r["city"]==city];display=group[0]["display"]; url=city_url(city)
    title=f"Events and Event Services in {display} | Koonafa"
    desc=f"Explore tailored event planning, weddings and corporate event services available for {display} briefs with Koonafa Global."
    # Avoid implying services not represented by this location collection.
    desc=f"Explore {len(group)} event service {('options' if len(group)>1 else 'option')} for {display} briefs. View detailed planning scopes and request a Koonafa proposal."
    body=f'<div class="kg-event-wrap">{crumb([("UAE Events",HUB),(display,None)])}{hero(c["region"]+" · UAE",f"Explore events in {display}","Your event. Planned around the destination.",c["context"],c["photo"],c["alt"],"events in "+display,"#event-services","Explore event services")}<section class="kg-event-sec" id="event-services"><h2>Explore event services</h2>{controls({r["offer"]["group"] for r in group},"Search "+display+" services")}<div class="kg-event-grid">{"".join(card(r) for r in group)}</div></section><section class="kg-event-sec"><h2>Local planning considerations</h2><p>{e(c["considerations"])}</p><p><a href="{HUB}">Browse all UAE destinations →</a></p></section></div>'
    return shell(title,url,desc,c["photo"],[("UAE Events",HUB),(display,url)],body)
def index(rows,cities):
    title="UAE Event Management & MICE Services | Koonafa"
    desc="Explore corporate events, conferences, MICE, destination weddings and ground logistics across the UAE. Request a tailored event proposal."
    cards=[]
    for city,c in cities.items():
        group=[r for r in rows if r["city"]==city];display=group[0]["display"];groups=sorted({r["offer"]["group"] for r in group})
        cards.append(f'<article class="kg-event-card" data-event-card data-search="{e(city+" "+display+" "+c["region"]+" "+" ".join(groups),quote=True)}" data-group="{e("|".join(groups),quote=True)}">{photo_markup(c["photo"],c["alt"])}<div class="kg-event-card-body"><p class="kg-event-kicker">{e(c["region"])}</p><h3>{e(display)}</h3><p>{len(group)} service {("options" if len(group)>1 else "option")} · {e(", ".join(groups))}</p><a href="{city_url(city)}">Explore {e(display)} →</a></div></article>')
    featured=[rows[i-1] for i in [2,9,10,11,12,13,21,33]]
    photos = ["/global/media/networking-1.webp","/global/media/networking-2.webp","/global/media/networking-5.webp","/global/media/networking-4.webp","/global/media/networking-6.webp",None,None,"/global/media/networking-3.webp"]
    tiles="".join(card({**r, "offer":{**r["offer"],"photo":photo,"alt":"Illustrative professional event networking"}} if photo else r).replace(' data-event-card',' data-featured-card') for r,photo in zip(featured,photos))
    carousel=f"""<section class="kg-event-sec kg-uae-carousel" aria-labelledby="uae-featured-title" data-uae-carousel id="services"><h2 id="uae-featured-title">Events, meetings &amp; celebrations.</h2><div class="kg-uae-track" aria-live="off" tabindex="0" aria-label="Featured event services">{tiles}</div><div class="kg-uae-controls"><button type="button" data-prev>Previous</button><button type="button" data-next>Next</button><button type="button" data-pause>Pause autoplay</button></div></section>"""
    body=f'<div class="kg-event-wrap">{crumb([("UAE Events",None)])}{hero("UAE Events & Experiences","Events that bring people together.","Distinctive experiences. Effortless coordination.",desc,HOME_IMG,"Illustrative business networking event","UAE event management","#destinations","Explore destinations")}<nav class="kg-event-nav" aria-label="UAE event navigation"><a href="/global/UAE/">UAE market hub</a><a href="/global/UAE/dubai/services/dmc-tmc/">UAE DMC</a><a href="#destinations">Browse destinations</a><a href="#services">Featured events</a></nav>{carousel}<section class="kg-event-sec" id="destinations"><h2>Find your event destination</h2>{controls({r["offer"]["group"] for r in rows},"Search an emirate or district")}<div class="kg-event-grid">{"".join(cards)}</div></section></div>'
    return shell(title,HUB,desc,HOME_IMG,[("UAE Events",HUB)],body)
def write_page(output,url,html,transform):
    p=path_for(output,url);assert not p.exists(),url
    p.parent.mkdir(parents=True,exist_ok=True)
    html,status=transform(html,str(p.relative_to(output)));assert status=="inner"
    p.write_text(html)
def reuse(output,r,rows):
    p=path_for(output,r["url"]);assert p.exists(),r["url"]
    html=p.read_text();assert 'class="kg-event-panel"' not in html
    html=html.replace("</head>",FONTS+ASSETS+"</head>",1)
    html=re.sub(r"<title>.*?</title>",lambda _:f"<title>{e(r['title'])}</title>",html,count=1,flags=re.I|re.S)
    for key in ("og:title","twitter:title"):
        pattern=rf'(<meta\s+(?:name|property)=["\']{re.escape(key)}["\']\s+content=)["\'][^"\']*["\']'
        html=re.sub(pattern,lambda m:m[1]+'"'+e(r['title'],quote=True)+'"',html,count=1,flags=re.I)

    anchor="</main>" if "</main>" in html else "</body>"
    html=html.replace(anchor,detail(r,rows,True)+anchor,1)
    p.write_text(html)
def build_uae_market_events(root,output,transform):
    rows,cities,services=load(root)
    for r in rows:
        if r["reuse"]=="yes":reuse(output,r,rows)
        else:write_page(output,r["url"],page(r,rows),transform)
    for city,c in cities.items():write_page(output,city_url(city),city_page(city,rows,c),transform)
    write_page(output,HUB,index(rows,cities),transform)
    urls=[HUB]+[city_url(c) for c in cities]+[r["url"] for r in rows if r["reuse"]=="no"]
    filename="sitemap-uae-events.xml"
    (output/filename).write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'<url><loc>{BASE+u}</loc></url>\n' for u in urls)+'</urlset>\n')
    p=output/"sitemap-index.xml"; txt=p.read_text();assert filename not in txt
    p.write_text(txt.replace("</sitemapindex>",f"  <sitemap><loc>{BASE}/{filename}</loc></sitemap>\n</sitemapindex>",1))
    print(f"UAE City Events: {len(rows)} intents ({len(rows)-sum(r['reuse']=='yes' for r in rows)} new, {sum(r['reuse']=='yes' for r in rows)} enhanced), {len(cities)} city collections + directory")
