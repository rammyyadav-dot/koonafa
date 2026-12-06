"""Build the Dubai event-company buyer guide and its navigation links."""
import json
import re
from html import escape

from build_uae_gsa import BASE, link, update_block, write
from dubai_mice_editorial import GUIDES, MICE

ROUTE = GUIDES + "event-management-companies-dubai/"
SERVICE = MICE + "b2b-event-management-company-dubai/"
LABEL = "Dubai Event Companies Guide"
TITLE = "Event Management Companies in Dubai | 2027 Guide"
DESCRIPTION = ("Compare 10 Dubai event management companies for 2027. Shortlist production, conferences, "
               "brand activations and MICE partners using a buyer checklist.")
BAYZAT = "https://www.bayzat.com/blog/event-management-companies-dubai/"
DET = "https://www.dubaidet.gov.ae/en/licences-and-permits/events-and-activations"

# Alphabetical directories avoid implying a scored ranking or endorsement.
COMPANIES = (
    ("Emerald Events & Exhibitions", "Exhibitions & event production", "https://emeralddxb.com/event-entertainment-dubai/",
     "Ask for a build and strike schedule, a sample production plan and a breakdown of any hired AV or stand fabrication."),
    ("entourage", "Creative campaigns & conferences", "https://entourageintl.com/",
     "Request a treatment that separates creative development, show production and any content adaptations for different markets."),
    ("Jannat Events", "Weddings & celebration-led briefs", "https://jannatevents.com/corporate-contact/",
     "Ask for examples that match your format, particularly if the brief includes corporate protocol or concurrent meeting sessions."),
    ("Max Events Dubai", "Corporate events & technical production", "https://maxeventsdubai.com/",
     "Request a staging and AV schedule showing rehearsals, crew coverage and how equipment failure is handled."),
    ("Mosaic Live", "Corporate & institutional events", "https://mosaiclive.com/",
     "Ask for a comparable programme and clarify how approvals, VIP arrival and show calling are handled."),
    ("Orbit Events & Promotions", "Live entertainment & activations", "https://www.linkedin.com/company/orbit-events-and-promotions",
     "Ask who contracts talent, handles cancellations and manages on-site staffing and venue coordination."),
    ("Panache Middle East", "Brand activations & retail experiences", "https://www.panachemiddleeast.com/",
     "Compare creative and fabrication costs separately, and agree how engagement will be measured at each location."),
    ("Purrple Orryx", "Corporate events & production", "https://www.purrpleorryx.com/",
     "Ask for a precise list of production deliverables, on-site roles and costs for changes after sign-off."),
    ("Sky High Events", "Employee events & product launches", "https://skyhigh.ae/",
     "For activities, check session capacity, weather alternatives and the supplier’s briefing and supervision plan."),
    ("Urban Events", "Experiential events", "https://www.urbanevents.ae/",
     "Ask how guest communications, creative approvals, build deadlines and production handovers are managed."),
)

FAQ = (
    ("How do I shortlist an event management company in Dubai?",
     "Shortlist by event format and comparable delivery experience. Send each agency the same dates, guest count, venue assumptions and scope, then compare itemised bids and named delivery teams."),
    ("Should I appoint an event agency, a DMC or a PCO?",
     "An event agency often leads creative and production. A DMC can manage destination logistics such as transfers, hotel blocks and offsites. A professional congress organiser may handle delegate registration, programme administration and exhibitors. Specify the lead and handoffs in the contract."),
    ("What should a Dubai event proposal include?",
     "Ask for venue and supplier assumptions, a run of show, an itemised budget, inclusions and exclusions, payment terms, change fees, insurance evidence and confirmation of who handles permits where required."),
)


def body():
    cards = "".join(
        f'<article class="wd-panel"><h3>{escape(name)}</h3><p><strong>{escape(scope)}</strong></p>'
        f'<p>{escape(question)}</p><p>{link("Company profile", source)}</p></article>'
        for name, scope, source, question in COMPANIES
    )
    questions = "".join(f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>" for q, a in FAQ)
    return f"""<figure class="wd-panorama"><img src="/india/media/events-detail-1080.webp" width="1080" height="698" alt="A banquet hall set for a corporate event" fetchpriority="high" decoding="async"><figcaption>Room layout, production and guest movement belong in the same brief.</figcaption></figure>
<section class="kb-section wd-section" id="trade-planning">
<p class="wd-lead">Start with the job you need an agency to lead. A sales conference, a trade exhibition and a product activation call for different teams, equipment and venue access.</p>
<p>This 2027 planning edition brings together ten Dubai event companies to research, arranged alphabetically. The starting list came from Bayzat’s earlier directory. The service descriptions reflect providers’ public profiles. Confirm availability, scope and current references with each provider before appointing a team.</p>
<p>{link("Compare the companies", "#companies")} · {link("Build your request for proposal", "#brief")}</p></section>
<section class="kb-section wd-section" id="companies"><h2>10 event management companies in Dubai</h2>
<div class="wd-grid wd-grid-3">{cards}</div></section>

<section class="kb-section wd-section" id="brief"><h2>Build a brief agencies can price</h2>
<div class="wd-grid wd-grid-3">
<article class="wd-panel"><h3>Programme and venue</h3><p>Share guest count, event and setup dates, preferred location, room layouts, accessibility needs and the timetable. Call out which space or accommodation is already held.</p></article>
<article class="wd-panel"><h3>Production and staffing</h3><p>List AV, staging, registration, language support, catering and transport. Ask which tasks are in-house, which are subcontracted and who is accountable on the show day.</p></article>
<article class="wd-panel"><h3>Commercial terms</h3><p>Set the budget currency, clarify taxes and supplier markups, and compare payment milestones, cancellation terms and change fees on the same assumptions.</p></article>
</div>
<div class="wd-callout"><h3>Verify responsibilities before signing</h3><p>Request a named project lead and a reference for an event of comparable size and format. Ask the venue and organiser to confirm who is responsible for any event permits and approvals that apply to the brief.</p><p>{link("Dubai DET event and activation guidance", DET)}</p></div>
</section>

<section class="kb-section wd-section" id="faqs"><h2>Questions to ask before appointing a partner</h2>{questions}</section>
<section class="kb-section wd-section"><div class="wd-contact"><h2>Discuss your Dubai event brief</h2><p>Send your date window, delegate range, budget and delivery scope so the first discussion can focus on venue, organiser and ground requirements.</p><p class="kb-actions">{link("Email Koonafa about your event", "mailto:Hello@koonafa.com?subject=Dubai%202027%20event%20brief")}</p></div></section>
<nav class="kb-section kb-links" aria-label="Related Dubai event resources"><h2>Continue planning</h2><ul>
<li>{link("Dubai Business Events & MICE Planning", MICE)}</li>
<li>{link("Koonafa B2B event management services", SERVICE)}</li>
<li>{link("Why Dubai for business events?", GUIDES + "why-dubai-business-events/")}</li>
<li>{link("Dubai corporate event costs", "/reports-and-resources/mice-buyer-guides/dubai-corporate-event-cost/")}</li>
<li>{link("Bayzat’s original event-company directory", BAYZAT)}</li></ul></nav>"""


def add_guide(document, dubai, file_for):
    html = document(TITLE, "Event Management Companies in Dubai: 2027 Guide", "", DESCRIPTION, ROUTE, dubai, body())
    html = html.replace('class="kb-page"', 'class="kb-page why-dubai"', 1)
    html = html.replace('class="kb-hero"', 'class="kb-hero wd-head"', 1)
    html = html.replace("</h1><p></p>", "</h1>", 1)
    html = html.replace(f"{BASE}/og-image.jpg", f"{BASE}/india/media/events-detail-1080.webp")
    html = html.replace("</head>", '<link rel="stylesheet" href="/global/mice-dmc/why-dubai.css">\n</head>', 1)

    def schema(match):
        graph = json.loads(match[1])
        graph["@graph"].append({"@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ
        ]})
        return '<script type="application/ld+json">' + json.dumps(graph, ensure_ascii=False).replace("<", "\\u003c") + "</script>"

    html = re.sub(r'<script type="application/ld\+json">(.*?)</script>', schema, html, count=1, flags=re.S)
    write(file_for(ROUTE), html)
    for path, mark, slot, content in (
        (MICE, "DUBAI EVENT COMPANIES NAV", "</nav>", link(LABEL, ROUTE)),
        (GUIDES, "DUBAI EVENT COMPANIES GUIDE", "</main>", f'<nav class="kb-section kb-links" aria-label="Event suppliers">{link(LABEL, ROUTE)}</nav>'),
        (SERVICE, "DUBAI EVENT COMPANIES SERVICE", "</main>", f'<nav class="kb-section kb-links" aria-label="Compare providers">{link("Compare Dubai event management companies", ROUTE)}</nav>'),
    ):
        target = file_for(path)
        write(target, update_block(target.read_text(encoding="utf-8"), mark, content, slot))
