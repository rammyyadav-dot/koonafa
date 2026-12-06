"""Original Dubai MICE hub and destination decision guide copy."""
import json
import re

from build_uae_gsa import BASE, ROOT, link, update_block, write

MICE = "/global/UAE/dubai/services/mice-events/"
GUIDES = MICE + "buyer-guides/"
WHY_DUBAI = GUIDES + "why-dubai-business-events/"
WHY_LABEL = "Why Dubai for Business Events?"
WHY_TITLE = "Why Dubai for Business Events? | Koonafa Global"
HUB_TITLE = "Dubai Business Events & MICE Planning | Koonafa Global"
HUB_DESCRIPTION = ("Plan meetings, conferences, incentives and exhibitions in Dubai. Compare venues, "
                   "room blocks, organiser roles and group logistics with Koonafa Global.")
WHY_DESCRIPTION = ("Evaluate Dubai for your next business event. Compare delegate routes, venue districts, "
                   "buyer fit, event economics and a practical bid checklist.")
VISIT_DUBAI = "https://www.visitdubai.com/en/mice"
VISIT_WHY = VISIT_DUBAI + "/why-dubai"

HUB_INTRO = """<p>Koonafa Global helps corporate planners, incentive houses and association teams turn a Dubai event brief into a shortlist. Start with dates, delegate numbers and agenda. Then compare function space, room blocks, ground logistics and responsibility for delivery on the same basis.</p>
<p>For a convention or exhibition, test hall access, breakout flow and organiser handoffs. For an incentive or leadership meeting, put transfer time, group activity capacity and weather alternatives into the programme before you request firm rates.</p>"""

WHY_BODY = f"""
<figure class="wd-panorama"><img src="/Dubai%20GSA%20Image%202.jpg" width="1400" height="867" alt="The Burj Khalifa and Downtown Dubai skyline" fetchpriority="high" decoding="async">
<figcaption>Downtown Dubai and the Burj Khalifa</figcaption></figure>
<section class="kb-section wd-section" id="trade-planning" aria-labelledby="fit">
<p class="wd-lead" id="fit">Dubai works well for meetings that bring international delegates together, connect them with regional buyers, or combine a business agenda with incentive travel.</p>
<p>Start with the route each delegate will actually take. Then shortlist venue districts based on room blocks, journey times, breakout space and where your speakers, sponsors and buyers need to be. A conference near the exhibition hall and a residential incentive at a resort solve different planning problems.</p></section>

<section class="kb-section wd-section" aria-labelledby="reasons"><h2 id="reasons">Why choose Dubai?</h2>
<div class="wd-grid">
<article class="wd-panel"><span>01</span><h3>International access</h3><p>Compare arrival windows by origin and check whether delegates will use DXB or DWC before pricing group transfers.</p></article>
<article class="wd-panel"><span>02</span><h3>Venue choice</h3><p>Shortlist a convention hall for exhibition space, an executive meeting room for privacy, or a resort for a residential programme.</p></article>
<article class="wd-panel"><span>03</span><h3>Relevant business audiences</h3><p>Start with the investors, speakers, association members or hosted buyers you want in the room. Build the district shortlist around them.</p></article>
<article class="wd-panel"><span>04</span><h3>Programmes beyond the meeting</h3><p>Check whether an evening reception, team activity or offsite dinner fits the group’s schedule and transport plan.</p></article>
</div></section>

<section class="kb-section wd-section" aria-labelledby="districts"><h2 id="districts">Find the right setting for your event</h2>
<div class="wd-grid">
<article class="wd-card"><img src="/Dubai%20GSA%20Image%202.jpg" width="1400" height="867" loading="lazy" decoding="async" alt="Downtown Dubai skyline"><div><h3>Trade Centre &amp; One Central</h3><p>For congresses and exhibitions, confirm hall access, loading slots, registration capacity and how delegates move between sessions.</p>{link("Compare event venues", MICE + "corporate-event-venues-dubai/")}</div></article>
<article class="wd-card"><img src="/Dubai%20GSA%20Image.jpg" width="408" height="612" loading="lazy" decoding="async" alt="Dubai Metro by the Museum of the Future"><div><h3>DIFC &amp; Downtown</h3><p>For executive meetings or finance events, check room privacy, nearby accommodation and journey times for speakers and guests.</p>{link("Explore DIFC meeting rooms", GUIDES + "difc-corporate-meeting-rooms/")}</div></article>
<article class="wd-card"><img src="/networking-featured.webp" width="1000" height="600" loading="lazy" decoding="async" alt="Business event delegates networking in an exhibition space"><div><h3>Expo City &amp; Dubai South</h3><p>For exhibition-led programmes, test hotel-to-hall travel and agree access for freight, production and supplier teams.</p>{link("Review Expo City venue options", MICE + "expo-city-dubai-conference-venues/")}</div></article>
<article class="wd-card"><img src="/dubai-palm-island-atlantis-hotel-aerial-view-.avif" width="740" height="415" loading="lazy" decoding="async" alt="Atlantis resort on Palm Jumeirah"><div><h3>Waterfront &amp; resort districts</h3><p>For incentives and residential meetings, check room blocks, activity capacity, dining and an indoor weather fallback.</p>{link("Explore Dubai incentive travel", MICE + "incentive-travel-dmc-dubai/")}</div></article>
</div></section>

<section class="kb-section wd-section" aria-labelledby="support"><h2 id="support">Get the right help for your Dubai event</h2>
<p>Dubai Business Events is the city’s official convention bureau and a destination resource for international business event planners. Use its public guidance when assessing destination support or preparing a conference bid.</p>
<div class="wd-callout"><h3>How Koonafa Global can help scope the programme</h3>
<p>We can discuss venue and accommodation shortlisting, ground logistics and the split of responsibilities between your organiser, venue and local service partners. Send dates, departure markets, delegate count, room nights and any bid deadline so the discussion starts with a workable brief.</p>
<p>{link("Dubai Business Events destination resource", VISIT_WHY)}</p></div></section>

<section class="kb-section wd-section" aria-labelledby="bid"><h2 id="bid">Build a credible bid and delivery plan</h2>
<div class="wd-grid wd-grid-3">
<article class="wd-panel"><h3>Cost the whole programme</h3><p>Compare the same agenda, production, catering, accommodation and transport scope. Record deposits, option expiry dates and cancellation exposure.</p></article>
<article class="wd-panel"><h3>Confirm supplier responsibilities</h3><p>Name the lead for venue operations, hotel rooming, registration, AV and ground transport. Include the approval and escalation contact for each.</p></article>
<article class="wd-panel"><h3>Ask for measurable sustainability</h3><p>Ask venues what they can report on meals, waste and energy. Record accessible transport options and plan shared transfers around actual demand.</p></article>
</div></section>

<section class="kb-section wd-section" id="event-enquiry" aria-labelledby="enquiry-title"><div class="wd-contact"><h2 id="enquiry-title">Shortlist Dubai for your next business event</h2>
<p>Share your date window, delegate range, room needs and planning budget.</p>
<p class="kb-actions">{link("Discuss your Dubai event brief", "mailto:Hello@koonafa.com?subject=Dubai%20business%20event%20shortlist")}</p></div></section>
<nav class="kb-section kb-links" aria-label="More Dubai event planning"><h2>Continue planning</h2>
<ul><li>{link("Dubai business events and MICE planning", MICE)}</li>
<li>{link("Dubai & Gulf event planning guides", GUIDES)}</li>
<li>{link("Dubai corporate event costs", "/reports-and-resources/mice-buyer-guides/dubai-corporate-event-cost/")}</li></ul></nav>"""

def apply_hub(html):
    html = re.sub(r"<title>.*?</title>", f"<title>{HUB_TITLE.replace('&', '&amp;')}</title>", html, count=1)
    for field, value in (("description", HUB_DESCRIPTION), ("title", HUB_TITLE)):
        names = r"(?:og:|twitter:)?" if field == "description" else r"(?:og:|twitter:)"
        safe = value.replace("&", "&amp;")
        html = re.sub(rf'(<meta\s+(?:name|property)="{names}{field}"\s+content=")[^"]*(")',
                      lambda match: match[1] + safe + match[2], html)
    def update_schema(match):
        schema = json.loads(match[1])
        for entry in schema.get("@graph", []):
            if entry.get("@type") in {"WebPage", "CollectionPage"} and entry.get("url") == BASE + MICE:
                entry.update(name=HUB_TITLE, description=HUB_DESCRIPTION)
        data = json.dumps(schema, ensure_ascii=False, separators=(",", ":")).replace("<", chr(92) + "u003c")
        return f'<script type="application/ld+json">{data}</script>'

    html = re.sub(r'<script type="application/ld\+json">(.*?)</script>', update_schema, html, count=1, flags=re.S)
    html = re.sub(r"<h1>.*?</h1>", "<h1>Dubai Business Events &amp; MICE Planning</h1>", html, count=1)
    html = re.sub(r'<p class="kw-subtitle">.*?</p>\s*', "", html, flags=re.S)
    html = re.sub(r'<!-- MICE BUYER HERO START -->.*?<!-- MICE BUYER HERO END -->\s*', "", html, flags=re.S)
    html = re.sub(r'<p class="punch">.*?</p>', '<p class="punch">Build your event around the business brief</p>', html, count=1)
    html = re.sub(r'<p class="lead">.*?</p>',
                  '<p class="lead">Compare Dubai venues, room blocks and group logistics for meetings, conferences, incentives and exhibitions.</p>',
                  html, count=1)
    html = html.replace('<a class="btn" href="#contact">Discuss Representation</a>',
                        '<a class="btn" href="#contact">Discuss Your Event Brief</a>', 1)
    html = html.replace('Specialist access. <em>Commercial clarity.</em>', 'Plan your <em>Dubai business event.</em>', 1)
    html, count = re.subn(r'(<h2 class="section-title">Plan your <em>Dubai business event\.</em></h2>\s*</div>\s*<div class="copy">).*?(</div>)',
                          lambda m: m[1] + HUB_INTRO +
                          f'<p>{link(WHY_LABEL, WHY_DUBAI)} · {link("Official Dubai Business Events resources", VISIT_DUBAI)}</p>' + m[2],
                          html, count=1, flags=re.S)
    assert count == 1
    html = html.replace("Share your mice &amp; corporate events goals, product details and target buyer segments. We'll discuss whether a scoped representation or marketing mandate is appropriate.",
                        "Share your dates, delegate numbers, hotel needs and target budget. We can discuss venue sourcing, accommodation and the ground scope.")
    html = html.replace("Let's build your <em>market position.</em>", "Scope your <em>Dubai event.</em>", 1)
    html = update_block(html, "DUBAI DESTINATION GUIDE NAV", link(WHY_LABEL, WHY_DUBAI), "</nav>")
    return html


def update_navigation(file, html, label, target):
    marker = "DUBAI MICE NAVIGATION"
    write(file, update_block(html, marker, link(label, target), "</nav>"))


def add_editorial(document, dubai, file_for):
    owner = file_for(MICE)
    write(owner, apply_hub(owner.read_text(encoding="utf-8")))
    content = document(WHY_TITLE, WHY_LABEL, "", WHY_DESCRIPTION, WHY_DUBAI, dubai, WHY_BODY)
    content = content.replace('class="kb-page"', 'class="kb-page why-dubai"', 1)
    content = content.replace('class="kb-hero"', 'class="kb-hero wd-head"', 1)
    content = content.replace("</h1><p></p>", "</h1>", 1)
    content = content.replace(f"{BASE}/og-image.jpg", f"{BASE}/Dubai%20GSA%20Image%202.jpg")
    content = content.replace("</head>", '<link rel="stylesheet" href="/global/mice-dmc/why-dubai.css">\n</head>', 1)
    write(file_for(WHY_DUBAI), content)
    directory = file_for(GUIDES)
    html = directory.read_text(encoding="utf-8")
    html = update_block(html, "DUBAI DESTINATION GUIDE",
                        f'<nav class="kb-section kb-links" aria-label="Destination decision">{link(WHY_LABEL, WHY_DUBAI)}</nav>',
                        "</main>")
    write(directory, html)
    file = ROOT / "global/UAE/dubai/services/index.html"
    update_navigation(file, file.read_text(encoding="utf-8"), "Business Events & MICE", MICE)
