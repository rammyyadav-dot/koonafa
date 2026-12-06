"""Conversion-focused editorial for the Dubai GSA city hub."""
import json
import re
from html import escape

from build_uae_gsa import link

DUBAI_ROUTE = "/gsa/uae/dubai/"
TITLE = "GSA Representation in Dubai | Koonafa Global"
DESCRIPTION = ("Reach UAE travel trade buyers with a scoped Dubai GSA mandate for passenger airlines, "
               "cargo carriers, luxury hotels, DMCs and tourism boards.")
FAQ = (
    ("What does a Dubai GSA do?",
     "A Dubai GSA represents a principal in agreed sales and marketing activities. The scope can include account development, trade distribution and commercial reporting for airlines, hotels, DMCs and tourism boards."),
    ("Can we test demand before opening a Dubai office?",
     "A scoped mandate lets you assess buyer interest and build a pipeline before committing to a branch. The principal and representative agree the operating scope and confirm applicable requirements before launch."),
    ("Who controls contracts, rates and ticketing?",
     "The principal sets approval boundaries. The mandate records who can approve rates, negotiate or sign contracts, and resolve buyer issues. Any ticketing or settlement authority is confirmed separately with the carrier and relevant parties."),
    ("What should we send for the first call?",
     "Send your product, target UAE buyers, current trade terms, launch timing and the authority you want the Dubai desk to have."),
)
GROUPS = (
    ("aviation", "Aviation", r"airline|aviation|aircraft|airport|cargo|freight|forwarder|charter.flight|private.jet|helicopter|gssa|bsp|ticket"),
    ("hospitality", "Hospitality", r"hotel|resort|bedbank|villa|residence|lodge|wellness|hospitality|retreat|golf"),
    ("trade", "Trade & MICE", r"mice|travel|tourism|dmc|fam.trip|roadshow|cruise|yacht|mobility|chauffeur|theme.park|culinary|wedding|convention|events"),
    ("advisory", "Advisory", r".*"),
)
ADVISORY = re.compile(r"tender.process|account.exclusions|quote.specification|consortia.rfp|market.entry|capacity.planning|settlement|calculator|checklist|cost|comparison|what.is")


def cards(items, *, ordered=False):
    return "".join(f'<article class="card">{f"<span class=\"no\">{i:02d}</span>" if ordered else ""}'
                   f'<h3>{escape(label)}</h3><p>{escape(copy)}</p></article>'
                   for i, (label, copy) in enumerate(items, 1))


def service_directory(children):
    groups = {key: [] for key, _, _ in GROUPS}
    for label, route in children:
        slug = route.rstrip("/").split("/")[-1]
        key = "advisory" if ADVISORY.search(slug) else next(key for key, _, pattern in GROUPS if re.search(pattern, slug))
        groups[key].append((label, route))
    groups["advisory"].append(("Compare Dubai and Abu Dhabi mandates", "/gsa/guides/dubai-vs-abu-dhabi/"))
    buttons = "".join(f'<button type="button" id="dubai-tab-{key}" data-dubai-tab="{key}">{escape(label)}</button>'
                      for key, label, _ in GROUPS)
    panels = "".join(f'<section class="dubai-service-panel" id="dubai-panel-{key}" data-dubai-panel="{key}">'
                     f'<h3>{escape(label)}</h3><ul class="gsa-network-links">'
                     + "".join(f'<li>{link(name, url)}</li>' for name, url in groups[key]) + "</ul></section>"
                     for key, label, _ in GROUPS)
    return f'<div data-dubai-directory><div class="dubai-service-tabs" aria-label="Dubai service categories" hidden>{buttons}</div>{panels}</div>'


def render(html, services, corridors, city_org):
    hero = re.search(r'<section class="hero">.*?</section>', html, re.S)
    assert hero, "Dubai GSA hero"
    image = ('<img src="/GSA%20Rep%20in%20Dubai.avif" width="1600" height="1067" '
             'alt="Burj Al Arab and Madinat Jumeirah on the Dubai waterfront" '
             'fetchpriority="high" decoding="async" data-gsa-hero-override>')
    opening = f'''<section class="hero">{image}<div class="shell herocopy">
<p class="eyebrow">Koonafa Global / Dubai Commercial Desk</p>
<h1>GSA Representation in Dubai</h1>
<p class="punch">Local sales. Global reach. Asset-light entry.</p>
<p class="lead">Build a UAE sales pipeline before you commit to a local office. Our Dubai desk represents passenger and cargo airlines, luxury hotels, DMCs and tourism boards in the travel trade.</p>
<a class="btn" href="#contact">Book a Market Entry Strategy Call</a>
</div></section>'''
    benefits = cards((
        ("Reach UAE buyers", "Target travel agencies, corporate accounts, tour operators and freight forwarders by fit. Give each prospect an offer they can quote or act on."),
        ("Expand without a branch commitment", "Test demand and build local distribution before investing in your own office and sales team."),
        ("Keep control from headquarters", "Set approval limits, sales KPIs and reporting cadence before launch. See which accounts are progressing and what has turned into business."),
    ))
    process = cards((
        ("Define the mandate", "Set target buyers, trade terms, account boundaries and revenue goals. Agree exactly what the Dubai desk can approve."),
        ("Activate the network", "Pitch the offer, qualify buyer interest and move viable accounts into negotiation. Keep the principal in control of contract approvals."),
        ("Scale what performs", "Track proposal progress and realised business by account. Adjust pricing, outreach and channel priorities against the results."),
    ), ordered=True)
    scope = cards((
        ("Passenger airlines & cargo carriers", "Develop route demand, activate agency sales and align freight outreach with the lanes and capacity you can offer."),
        ("Luxury hotels & resorts", "Build leisure trade, MICE and corporate demand around quote-ready rates and clear contracting terms."),
        ("DMCs & tourism boards", "Put bookable programmes in front of suitable UAE buyers and build trade campaigns around clear distribution goals."),
    ))
    ready = "".join(f'<li><strong>{escape(label)}</strong>{escape(copy)}</li>' for label, copy in (
        ("Product–market fit", "Is the offer priced and packaged for the UAE buyers you want to win?"),
        ("Distribution readiness", "Can the trade quote, book and service the product using your rates, contracts and systems?"),
        ("Sales governance", "Who can approve terms, which KPIs matter and when will headquarters review results?"),
        ("Commercial runway", "What budget and review milestones will you commit to over the next 12–24 months?"),
    ))
    faq = "".join(f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>" for q, a in FAQ)
    regional = [*corridors, ("Abu Dhabi GSA", "/gsa/uae/abu-dhabi/"), ("Ras Al Khaimah GSA", "/gsa/uae/ras-al-khaimah/"),
                ("UAE GSA overview", "/gsa/uae/"), ("Dubai hospitality and tourism expertise", "/global/UAE/dubai/services/")]
    region_links = " · ".join(link(label, url) for label, url in regional)
    body = f'''
<section class="section"><div class="shell"><h2 class="section-title">Your commercial mandate, executed.</h2><div class="cards">{benefits}</div></div></section>
<section class="section cream"><div class="shell"><h2 class="section-title">Clarity. Connections. <em>Commercial action.</em></h2><div class="cards">{process}</div></div></section>
<section class="section"><div class="shell"><h2 class="section-title">Built for market leaders.</h2><div class="cards">{scope}</div></div></section>
<section class="section cream" id="dubai-services"><div class="shell"><h2 class="section-title">Explore Dubai services</h2>{service_directory(services)}</div></section>
<section class="section gsa-local"><div class="shell"><h2 class="section-title">Are you ready for Dubai?</h2><ol>{ready}</ol></div></section>
<section class="section"><div class="shell copy"><h2 class="section-title">Frequently asked questions</h2><div class="gsa-faq">{faq}</div>
<p class="dubai-market-links"><strong>Explore other markets</strong><br>{region_links}</p></div></section>
<section class="cta" id="contact"><div class="shell ctainner"><div>
<h2>Turn UAE opportunity into <em>an active pipeline.</em></h2>
<p>Tell us what you sell, who you want to reach and when you plan to launch. We’ll use that brief to scope your Dubai mandate.</p></div>
<a class="btn" href="mailto:Hello@koonafa.com?subject=Dubai%20GSA%20market%20entry%20strategy%20call">Scope Your Dubai Mandate</a>
</div></section>'''
    end = html.index("</main>", hero.end())
    html = html[:hero.start()] + opening + body + html[end:]
    html = html.replace('<main id="main">', '<main id="main" class="dubai-journey">', 1)
    html = re.sub(r"<title>.*?</title>", f"<title>{TITLE}</title>", html, count=1)
    for field, value in (("title", TITLE), ("description", DESCRIPTION)):
        names = "(?:og:|twitter:)?" if field == "description" else "(?:og:|twitter:)"
        html = re.sub(rf'(<meta (?:property|name)="{names}{field}" content=")[^"]*(")',
                      lambda m: m[1] + escape(value, quote=True) + m[2], html)

    def schema(match):
        data = json.loads(match[1])
        graph = [e for e in data["@graph"] if e.get("@type") != "FAQPage"]
        for e in graph:
            if e.get("@type") == "WebPage":
                e.update(name=TITLE, description=DESCRIPTION)
        graph.extend((city_org, {"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": question, "acceptedAnswer": {"@type": "Answer", "text": answer}}
            for question, answer in FAQ
        ]}))
        data["@graph"] = graph
        return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False).replace("<", "\\u003c") + "</script>"

    html = re.sub(r'<script type="application/ld\+json">(.*?)</script>', schema, html, count=1, flags=re.S)
    return html.replace("</head>", '<script src="/gsa/dubai-directory.js" defer></script></head>', 1)
