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

WHY_BODY = f"""<section class="kb-section" id="trade-planning" aria-labelledby="fit">
<h2 id="fit">When Dubai makes sense for business events</h2>
<p>Dubai is worth shortlisting when a programme needs international arrivals, several venue formats and access to regional buyers or speakers within the same trip. Test those advantages against your actual delegate origins and agenda before placing a hotel or hall option.</p>
<h2>Choose a district around the programme</h2>
<ul>
<li><strong>Trade Centre and One Central.</strong> Start here for conferences with an exhibition component. Check hall access, loading windows and whether meetings can sit alongside the show without disrupting group movement.</li>
<li><strong>DIFC and Downtown.</strong> Consider these areas for executive meetings, investor roundtables and finance-focused events. Check meeting-room privacy, delegate arrival windows and the evening transfer plan.</li>
<li><strong>Expo City and Dubai South.</strong> Evaluate this corridor for programmes using the exhibition district. Model journeys from confirmed room blocks and check supplier access for setup and strike.</li>
<li><strong>Waterfront and resort districts.</strong> Use these for an incentive or residential meeting when the property can support breakouts, dining and activities close together. Ask for an indoor alternative and a wet-weather transfer plan.</li>
</ul>
<h2>Validate the business case before you bid</h2>
<ol>
<li><strong>Map delegate arrivals.</strong> Compare flight arrival windows by origin and verify the actual airport, baggage assumptions and last coach departure.</li>
<li><strong>Price the full programme.</strong> Compare meeting hire, AV, catering minimums, room-block terms, transfers and evening events. Record payment milestones and who carries cancellation exposure.</li>
<li><strong>Test sector fit.</strong> For finance, technology, healthcare or trade events, identify the speakers, sponsors or hosted buyers the programme needs. Confirm calendars and availability before basing a bid on their participation.</li>
<li><strong>Set operational and sustainability requirements.</strong> Specify accessibility, dietary coverage, AV redundancy, group transfer planning and the waste or energy information you want suppliers to report.</li>
</ol>
<h2>Who can help with a Dubai event bid?</h2>
<p>Dubai Business Events is the official destination convention bureau. Its public resources can help planners understand destination and bid support. Koonafa Global’s commercial brief focuses on comparing venue and accommodation proposals, defining the ground scope and identifying handoffs between the principal, venue and event partners.</p>
<p>For a shortlist, send your date window, origin markets, delegate range, room nights and headline budget. Include the agenda, any site inspection deadline and the date the decision committee needs a recommendation.</p>
<p class="kb-actions">{link("Discuss your Dubai event brief", "mailto:Hello@koonafa.com?subject=Dubai%20business%20event%20shortlist")}</p>
<nav class="kb-links" aria-label="Related Dubai event planning pages"><h2>Continue planning</h2>
<ul><li>{link("Dubai business events and MICE planning", MICE)}</li>
<li>{link("Compare Dubai corporate venues", MICE + "corporate-event-venues-dubai/")}</li>
<li>{link("Read about Dubai event budgets", "/reports-and-resources/mice-buyer-guides/dubai-corporate-event-cost/")}</li>
<li>{link("Visit Dubai destination research", VISIT_WHY)}</li></ul></nav></section>"""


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
    content = document(WHY_TITLE, WHY_LABEL, "Test the destination against your delegate and event brief",
                       WHY_DESCRIPTION, WHY_DUBAI, dubai, WHY_BODY, action=("Read the decision guide", "#trade-planning"))
    write(file_for(WHY_DUBAI), content)
    directory = file_for(GUIDES)
    html = directory.read_text(encoding="utf-8")
    html = update_block(html, "DUBAI DESTINATION GUIDE",
                        f'<nav class="kb-section kb-links" aria-label="Destination decision">{link(WHY_LABEL, WHY_DUBAI)}</nav>',
                        "</main>")
    write(directory, html)
    file = ROOT / "global/UAE/dubai/services/index.html"
    update_navigation(file, file.read_text(encoding="utf-8"), "Business Events & MICE", MICE)
