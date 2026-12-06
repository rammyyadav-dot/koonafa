"""Editorial content for the canonical Dubai GSA service page."""
import re
from html import escape

from build_uae_gsa import update_block

TITLE = "GSA Representation Dubai | Koonafa Global"
TAGLINE = "Refine your Dubai mandate before launch"
DESCRIPTION = ("Refine your Dubai mandate before launch. Explore outsourced GSA representation in Dubai "
               "for airlines, luxury hotels and overseas DMCs.")

INTRO = ("GSA representation in Dubai gives international airlines, hotel groups and overseas destination "
         "management companies (DMCs) a way to develop UAE trade sales through a defined commercial mandate. "
         "A General Sales Agent can help position your offer with travel agencies, corporate buyers, tour operators "
         "and aviation partners. Koonafa Global starts by agreeing the target accounts, scope and reporting needed "
         "to assess demand before you commit to a local branch.")

FAQ = [
    ("What is a General Sales Agent (GSA) in Dubai?",
     "A General Sales Agent is an appointed commercial representative. The mandate can cover B2B sales, trade marketing and agency relationships for an airline, hotel brand or destination management company."),
    ("How does Koonafa Global structure a Dubai GSA mandate?",
     "We agree the market proposition, buyer segments, scope of outreach and reporting with the principal. The mandate specifies who can approve rates, sign contracts, invoice and handle service escalations."),
    ("Which sectors does Koonafa Global represent in Dubai?",
     "Koonafa Global discusses commercial mandates for passenger airlines, air cargo operators, hotels, resorts, overseas DMCs and tourism organisations. Each engagement is scoped to the principal’s needs and applicable requirements."),
]

POSITIONING = """<h3>Structuring commercial representation before opening a branch</h3>
<p>An outsourced commercial sales mandate can help a travel principal test demand and develop trade accounts before committing to a local office and permanent sales team. Compare costs and responsibilities for the same scope, including customer support and sales reporting.</p>
<h3>Aligning aviation, hospitality and DMC offers for Dubai buyers</h3>
<p>Dubai agencies, tour operators and corporate desks need clear prices, trade terms and an escalation contact. Put together a fare, room offer or itinerary they can quote before starting GCC buyer outreach.</p>"""

SCOPE = """<h3>Passenger and cargo airline representation</h3>
<p>A passenger brief can cover agency engagement, route education and offline market development. A cargo brief should specify lanes, available capacity and target forwarders. Agree any reservation, ticketing or settlement responsibilities with the carrier.</p>
<h3>Luxury hotel, resort and overseas DMC distribution</h3>
<p>Define a list of trade accounts, corporate RFPs or consortia to approach. Match seasonal campaigns, roadshows and familiarisation trips to offers that buyers can quote and suppliers can fulfil.</p>
<h3>Market intelligence and trade positioning</h3>
<p>Use feedback from Dubai travel planners and corporate buyers to refine your rates, inclusions and sales materials.</p>"""

CHECKPOINT = """<section class="section gsa-local" aria-labelledby="gsa-local-heading"><div class="wrap shell copy">
<h2 id="gsa-local-heading">A buyer checkpoint for Dubai</h2>
<p>Use these four questions to compare prospective Dubai representatives against the same brief.</p>
<ol>
<li><strong>Mandate clarity.</strong> Which buyer segments, sales deliverables and reporting dates will the agreement cover?</li>
<li><strong>Portfolio fit.</strong> Which current clients overlap with your routes or destination category? List your house accounts and any excluded territories.</li>
<li><strong>Commercial governance.</strong> Who can approve rates, sign agency contracts, invoice and resolve service issues?</li>
<li><strong>Scope for growth.</strong> What would change if you add routes, buyer segments or GCC markets? Ask for a sample report that separates opportunities from booked business.</li>
</ol>
<p><a href="https://www.visitdubai.com/en/">Dubai Department of Economy and Tourism</a> · <a href="/global/UAE/gsa/#dubai">Dubai GSA directory</a></p>
</div></section>"""


def apply_editorial(document):
    document = document.replace("<body>", '<body class="gsa-refresh">', 1)
    if 'href="/gsa/network.css"' not in document:
        document = document.replace("</head>", '<link rel="stylesheet" href="/gsa/network.css"></head>', 1)
    document = re.sub(r'<title>.*?</title>', f'<title>{TITLE}</title>', document, count=1)
    for field, value in (("description", DESCRIPTION), ("title", TITLE)):
        fields = f"(?:og:|twitter:)?{field}" if field == "description" else "(?:og:|twitter:)title"
        document = re.sub(rf'(<meta (?:property|name)="{fields}" content=")[^"]*(")',
                          lambda m: m[1] + escape(value, quote=True) + m[2], document)
    for class_, value in (("punch", TAGLINE), ("lead", INTRO)):
        document = re.sub(rf'<p class="{class_}">.*?</p>',
                          lambda _: f'<p class="{class_}">{escape(value)}</p>', document, count=1, flags=re.S)
    edits = [
        ("Outsourced commercial sales mandate.", POSITIONING),
        ("The right partners.", SCOPE),
    ]
    for heading, copy in edits:
        pattern = rf'({re.escape(heading)}(?:(?!</section>).)*?<div class="copy">).*?(</div>)'
        document, count = re.subn(pattern, lambda m: m[1] + copy + m[2], document, count=1, flags=re.S)
        assert count == 1, heading
    for heading, copy in (
        ("Define the proposition", "Review your product, rates and target segments. Agree territory and account boundaries, then prepare trade materials for the first outreach."),
        ("Reach suitable partners", "Select retail agencies, corporate travel managers, wholesalers or aviation partners according to the product and distribution brief."),
        ("Measure the opportunity", "Review buyer feedback, qualified opportunities and contracting progress. Report confirmed bookings separately from open deals."),
    ):
        document, count = re.subn(rf'(<h3>{heading}</h3>\s*<p>).*?(</p>)',
                                  lambda m: m[1] + copy + m[2], document, count=1, flags=re.S)
        assert count == 1, heading
    document = document.replace("Three practical workstreams help shape a disciplined brief for this specific market theme.",
                                "A Dubai GSA mandate starts with three practical steps.")
    document = document.replace("Share your gsa representation dubai goals, product details and target buyer segments. We'll discuss whether a scoped representation or marketing mandate is appropriate.",
                                "Share your product, target accounts and UAE launch plans to discuss the right scope for your Dubai representation mandate.")
    return update_block(document, "UAE GSA LOCAL BUYER CHECKPOINT", CHECKPOINT, "</main>")


def buyer_brief():
    answers = "".join(f"<details><summary>{escape(question)}</summary><p>{escape(answer)}</p></details>"
                      for question, answer in FAQ)
    return f"""<section class="section" aria-labelledby="uae-gsa-brief"><div class="wrap shell copy">
<h2 id="uae-gsa-brief">GSA representation in Dubai: Scope, governance and market fit</h2>
<p>Compare an outsourced sales mandate and a direct Dubai office against the same buyer coverage, sales activities and ongoing obligations. Confirm the operating entity and any required approvals before agreeing the launch scope.</p>
<h3>Key deliverables across trade outreach, contracting and reporting</h3>
<p>Ask for a named account plan, a schedule for trade outreach and a sample pipeline report. The contract should establish who has authority to negotiate terms, approve offers and manage buyer issues.</p>
<div class="gsa-faq" aria-labelledby="gsa-faq-title">
<h2 id="gsa-faq-title">Frequently asked questions on appointing a Dubai GSA</h2>
{answers}
</div>
<p>Koonafa Global provides independent commercial representation and trade marketing. Regulatory approvals and carrier-authorised activities depend on the agreed scope.</p>
<p><a href="/uae-gsa/dubai/">Explore Dubai GSA services and buyer guides</a></p>
</div></section>"""
