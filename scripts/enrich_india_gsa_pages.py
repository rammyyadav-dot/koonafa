#!/usr/bin/env python3
"""Add a page-specific "commercial scope" section and extra FAQs to selected
/gsa/india/<service>/ pages that otherwise share template copy.

For each page: engagement models, target distribution channels, coverage,
what the principal needs to provide, two FAQs written for that vertical,
descriptive sibling links, plus an Organization node in the Service JSON-LD
and the new FAQs in the FAQPage JSON-LD. Idempotent (marker comments).

    python3 scripts/enrich_india_gsa_pages.py
"""
import json
import re
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE = "https://www.koonafa.com"
ORG = {"@type": "Organization", "@id": BASE + "/global#organization", "name": "Koonafa Global",
       "url": BASE + "/global", "email": "Hello@koonafa.com"}
START, END = "<!-- GSA SCOPE START -->", "<!-- GSA SCOPE END -->"

METROS = "Delhi NCR, Mumbai, Bengaluru, Hyderabad, Chennai, Pune and other major outbound hubs"

# slug: dict(h2, intro, models, channels, coverage, inputs, faqs, related)
PAGES = {
    "enterprise-travel-sales": dict(
        h2="How an enterprise travel mandate works in India",
        intro="For TMCs and corporate travel brands that need Indian enterprise accounts without a full local sales team.",
        models=["Retainer with agreed pipeline and meeting KPIs", "Success-linked fees on accounts won", "Project-based RFP and tender support"],
        channels=["Corporate procurement and travel managers", "Indian offices of multinationals", "Corporate travel consultants", "Domestic TMCs seeking fulfilment partners"],
        coverage=METROS,
        inputs=["Target industries and account size", "Service model, SLAs and technology stack", "Pricing and fee structure for Indian clients"],
        faqs=[("How long does an enterprise sales cycle usually take in India?",
               "Corporate travel decisions usually pass through procurement, finance and travel-manager review, so we plan for a multi-stage cycle and report pipeline by stage rather than promising a closing date."),
              ("Do you respond to corporate travel RFPs on our behalf?",
               "We prepare and coordinate the response with you. Pricing, contract terms and final submission stay under your approval.")],
        related=[("Corporate travel GSA in India", "/gsa/india/corporate-travel-gsa/"), ("TMC representation in India", "/gsa/india/tmc-representation/"),
                 ("B2B TMC network India", "/gsa/india/b2b-tmc-network/"), ("SMB and mid-market business travel", "/gsa/india/smb-business-travel/")]),
    "business-travel-gsa-mumbai-delhi": dict(
        h2="Business travel representation across Mumbai and Delhi",
        intro="Two metros hold most of the corporate buyers a travel supplier needs to reach. This mandate covers both under one brief.",
        models=["Dual-metro desk with one reporting line", "Account-based sales plan by industry", "Supplier-led corporate programme launches"],
        channels=["Corporate travel desks and procurement", "Managed travel companies in both metros", "Corporate airline and hotel programme buyers", "Executive assistants and travel coordinators"],
        coverage="Mumbai and Delhi NCR, with extension to Bengaluru and Hyderabad on request",
        inputs=["Corporate fares, rates or programme terms", "Reporting and rebate rules", "Named accounts to include or exclude"],
        faqs=[("Why cover Mumbai and Delhi together?",
               "Many Indian corporates book from head offices in one metro for staff in both. A joint brief avoids two teams pitching the same account."),
              ("Can the mandate cover airline and hotel corporate programmes?",
               "Yes. Airline and hotel programmes are scoped separately so rates, eligibility and reporting rules stay clear.")],
        related=[("Enterprise travel sales agency", "/gsa/india/enterprise-travel-sales/"), ("Corporate travel GSA India", "/gsa/india/corporate-travel-gsa/"),
                 ("Mumbai GSA desk", "/gsa/india/mumbai/"), ("Delhi NCR GSA desk", "/gsa/india/delhi-ncr/")]),
    "smb-business-travel": dict(
        h2="How an SMB and mid-market travel mandate works",
        intro="Smaller Indian companies buy differently from enterprises: faster decisions, lighter procurement and more online booking.",
        models=["Channel-led distribution through partners", "Performance fees on activated accounts", "Launch campaign plus quarterly review"],
        channels=["Regional and online corporate TMCs", "Corporate booking platforms", "Travel aggregators serving SMEs", "Business associations and chambers"],
        coverage="Tier-1 and tier-2 business cities, starting with " + METROS,
        inputs=["Self-serve or assisted booking journey", "Pricing for lower-volume accounts", "Support hours and servicing model"],
        faqs=[("What makes the SMB segment different from enterprise?",
               "Buyers are founders or finance leads, not procurement teams, so offers must be simple to understand, quick to start and supported at low volume."),
              ("Which partners work best for SMB distribution?",
               "Usually TMCs and platforms that already serve smaller companies. We shortlist partners by segment fit, then agree activation targets with you.")],
        related=[("Enterprise travel sales", "/gsa/india/enterprise-travel-sales/"), ("B2B TMC network", "/gsa/india/b2b-tmc-network/"),
                 ("Corporate travel solutions", "/gsa/india/corporate-travel-solutions/")]),
    "b2b-tmc-network": dict(
        h2="Building a B2B TMC network in India",
        intro="Reach Indian corporates through travel management companies that already hold the account relationships.",
        models=["Partner onboarding and activation programme", "Override or commission structure by partner tier", "Quarterly partner reviews with production reporting"],
        channels=["National and regional TMCs", "Corporate travel consultants", "Consolidators serving corporate agents", "Sub-agent and portal networks"],
        coverage=METROS,
        inputs=["Partner eligibility and tier criteria", "Content, rates and booking access for TMCs", "Support contacts for partner servicing"],
        faqs=[("How do you choose which TMCs to onboard?",
               "We screen by corporate client base, booking volumes, technology fit and servicing capability, then agree a shortlist with you before outreach."),
              ("Can TMC partners book through our existing systems?",
               "That depends on your distribution set-up. We map which booking channels TMCs can use before launch.")],
        related=[("TMC representation in India", "/gsa/india/tmc-representation/"), ("Corporate travel fulfilment partner", "/gsa/india/corporate-travel-fulfilment/"),
                 ("Corporate travel GSA", "/gsa/india/corporate-travel-gsa/")]),
    "wedding-planner-network": dict(
        h2="How wedding planner network access works",
        intro="Destination weddings are won through planners. This mandate puts your venue in front of the ones who place high-value celebrations abroad.",
        models=["Planner showcase and fam-visit programme", "Venue advocacy retainer", "Per-event sales support on live enquiries"],
        channels=["Destination wedding planners", "Luxury wedding houses and designers", "Wedding desks at travel agencies", "DMCs and venue partners"],
        coverage="Planner hubs in " + METROS,
        inputs=["Venue capacity, buyout and catering rules", "Seasonality and blackout dates", "Planner commission and hold policy"],
        faqs=[("Do planners expect commission on wedding bookings?",
               "Practices vary by planner and venue. We confirm your commission and hold terms up front so planners can quote with confidence."),
              ("How do you qualify planners before a showcase?",
               "We look at the events they plan, guest sizes and budgets, and whether they place weddings overseas, so the invitation list matches your venue.")],
        related=[("Destination wedding GSA India", "/gsa/india/destination-wedding-gsa/"), ("Luxury event venue representation", "/gsa/india/luxury-event-venues/"),
                 ("Conference venue promotion", "/gsa/india/conference-venue-promotion/"), ("Mumbai wedding tourism desk", "/gsa/india/mumbai/")]),
    "luxury-event-venues": dict(
        h2="How luxury event venue representation works",
        intro="Premium venues need introductions to planners and corporate buyers, not volume leads.",
        models=["Venue sales retainer with planner pipeline KPIs", "Site-inspection and showcase programmes", "Enquiry-to-contract support on live bids"],
        channels=["Event and wedding planners", "MICE agencies and corporate event buyers", "Brand and entertainment event houses", "Luxury travel advisors"],
        coverage=METROS,
        inputs=["Space, capacity and catering specifications", "Buyout rules, minimums and lead times", "Preferred supplier and licensing constraints"],
        faqs=[("How do you present a venue to Indian planners?",
               "Through targeted introductions, site-inspection invitations and a clear specification pack, so planners can judge fit quickly."),
              ("Can you support corporate events as well as weddings?",
               "Yes, if the venue is set up for it. We brief corporate buyers separately because their approval and budget processes differ.")],
        related=[("Wedding planner network access", "/gsa/india/wedding-planner-network/"), ("MICE representation in India", "/gsa/india/mice-representation/"),
                 ("Conference venue promotion", "/gsa/india/conference-venue-promotion/"), ("MICE roadshows and trade events", "/gsa/india/mice-roadshows/")]),
    "sports-hospitality-gsa": dict(
        h2="How a sports hospitality GSA mandate works",
        intro="Hospitality tickets, packages and travel for major sporting events, sold through Indian buyers who serve fans and corporates.",
        models=["Allocation-based sales with agreed ticket categories", "Package building with travel and stay partners", "Event-window campaign with weekly reporting"],
        channels=["Sports tour operators", "Corporate hospitality and incentive buyers", "Luxury travel agents", "Event DMCs and ticket resellers"],
        coverage=METROS,
        inputs=["Official ticket and hospitality allocation rules", "Resale and transfer restrictions", "Event dates and cancellation terms"],
        faqs=[("Can you sell official hospitality tickets in India?",
               "Only within the rights and allocation your organisation holds. We confirm authorised sales channels and resale rules before any outreach."),
              ("How early should we appoint a sports hospitality GSA?",
               "As early as the allocation is confirmed. Packaging with travel and accommodation takes lead time, and buyers plan around event windows.")],
        related=[("Sports tourism representation", "/gsa/india/sports-tourism-representation/"), ("Corporate incentive travel", "/gsa/india/corporate-incentive-travel/"),
                 ("Shows and entertainment ticketing", "/gsa/india/shows-entertainment-ticketing/")]),
    "airline-sales-management": dict(
        h2="How outsourced airline sales management works",
        intro="For carriers that want trade sales activity in India without staffing a full commercial team.",
        models=["Outsourced sales team under carrier direction", "Account management for agents and corporates", "Launch support for new routes or fares"],
        channels=["Travel agencies and consolidators", "Corporate accounts and TMCs", "OTAs and online agents", "Group and MICE travel buyers"],
        coverage=METROS,
        inputs=["Routes, fares and distribution rules", "Agency commission and incentive structure", "Approval limits and escalation contacts"],
        faqs=[("Does this require an airline GSA appointment?",
               "Not by itself. Sales management supports commercial activity under the carrier's direction, and any ticketing or settlement authority is confirmed separately with the carrier."),
              ("How is performance measured?",
               "By agreed trade KPIs such as agencies activated, accounts visited and sales pipeline, reported against the targets set at kickoff.")],
        related=[("Airline GSA in India", "/gsa/india/airline-gsa/"), ("Passenger airline GSA services", "/gsa/india/passenger-airline-gsa/"),
                 ("Offline carrier representation", "/gsa/india/offline-carrier-representation/"), ("What is an airline GSA?", "/gsa/guides/what-is-an-airline-gsa/")]),
    "incentive-destination-marketing": dict(
        h2="How incentive destination marketing works",
        intro="Corporate incentive programmes are decided by a small group of planners. This mandate puts your destination on their shortlist.",
        models=["Destination campaign with planner outreach", "Site visits and fam trips for decision-makers", "Proposal and bid support on live incentives"],
        channels=["Incentive and MICE agencies", "Corporate HR and rewards teams", "Event management companies", "DMCs and travel agents with incentive desks"],
        coverage=METROS,
        inputs=["Destination assets and group capacity", "Seasonality and lead times", "Tourism board or supplier co-funding rules"],
        faqs=[("What drives incentive destination choice for Indian companies?",
               "Typically group capacity, flight access, visa ease, budget fit and the experiences on offer. We position your destination against the criteria planners actually use."),
              ("Do you organise fam trips for incentive planners?",
               "Yes. We select attendees, shape the itinerary and follow up so the visit leads to proposals.")],
        related=[("Corporate incentive travel representation", "/gsa/india/corporate-incentive-travel/"), ("Destination marketing agency", "/gsa/india/destination-marketing-agency/"),
                 ("FAM trip management", "/gsa/india/destination-fam-trips/"), ("MICE representation", "/gsa/india/mice-representation/")]),
    "museum-culture-attractions": dict(
        h2="How museum and cultural attraction representation works",
        intro="Cultural attractions reach Indian travellers through agents and tour operators who build them into itineraries.",
        models=["Trade rate and ticketing programme", "Itinerary-inclusion campaign with tour operators", "Seasonal promotion with reporting"],
        channels=["Outbound tour operators and agents", "OTAs and experience platforms", "DMCs building city itineraries", "Cultural and educational tour specialists"],
        coverage=METROS,
        inputs=["Ticket types, trade rates and validity", "Booking and redemption process", "Opening hours, closures and group rules"],
        faqs=[("Can Indian agents sell our tickets directly?",
               "If you provide a trade booking route and rates, yes. We set up the terms and onboard agents who can sell and service them."),
              ("How do you make a cultural attraction relevant to Indian travellers?",
               "By connecting it to the itineraries Indian groups and families already book, with clear information on timing, languages and inclusions.")],
        related=[("Attraction ticket distribution", "/gsa/india/attraction-ticket-distributor/"), ("Theme park GSA", "/gsa/india/theme-park-gsa/"),
                 ("Shows and entertainment ticketing", "/gsa/india/shows-entertainment-ticketing/")]),
    "private-aviation-representation": dict(
        h2="How private aviation representation works",
        intro="Private aviation is sold through trusted introductions. This mandate opens them for operators and charter brands.",
        models=["Broker and concierge introduction programme", "Operator representation with quote support", "Event-led activity around business and leisure demand"],
        channels=["Charter brokers", "Family offices and wealth advisers", "Corporate flight and travel departments", "Luxury concierge and travel advisors"],
        coverage="Delhi NCR, Mumbai, Bengaluru and Hyderabad, with other cities as demand requires",
        inputs=["Aircraft types, bases and operating authority", "Quote and booking process", "Safety, licensing and insurance documents"],
        faqs=[("Do you operate or sell charter flights directly?",
               "We represent operators and introduce them to buyers. The operator remains responsible for flight operations, licences and contracts."),
              ("What documents will Indian brokers ask for?",
               "Operating certificates, insurance, safety records and aircraft details. Buyers expect to verify these before they quote.")],
        related=[("Private jet charter GSA", "/gsa/india/private-jet-charter-gsa/"), ("Charter flight GSA", "/gsa/india/charter-flight-gsa/"),
                 ("VIP FBO representation", "/gsa/india/vip-fbo-representation/"), ("Business aviation services", "/gsa/india/business-aviation-services/")]),
    "rail-mobility-representation": dict(
        h2="How rail and mobility pass distribution works",
        intro="Rail passes and scenic trains sell best when agents understand routes, validity and booking rules.",
        models=["Agent training and product certification", "Trade rate programme with booking access", "Seasonal campaigns tied to outbound peaks"],
        channels=["Europe and long-haul specialist agents", "OTAs and online sellers", "Tour operators packaging rail", "Luxury and experience travel advisors"],
        coverage=METROS,
        inputs=["Pass types, validity and reservation rules", "Trade rates and booking access", "Support contacts for changes and refunds"],
        faqs=[("Why do agents find rail passes hard to sell?",
               "Rules on validity, reservations and supplements vary by country, so agents need clear training and quick access to answers."),
              ("Can you promote scenic and luxury trains as well as passes?",
               "Yes. Scenic and luxury journeys are positioned to different buyers than point-to-point passes, so we brief them separately.")],
        related=[("Luxury train representation (UAE and India)", "/gsa/uae/dubai/luxury-tourist-train-representation-india-uae/"), ("B2B travel trade partner", "/gsa/india/b2b-travel-trade-partner/"),
                 ("Ground transportation B2B", "/gsa/india/ground-transportation-b2b/")]),
    "theme-park-gsa": dict(
        h2="How a theme park GSA mandate works in India",
        intro="Parks sell to Indian families and groups through agents, OTAs and wholesalers who need dated, easy-to-book inventory.",
        models=["Trade rate and allotment programme", "Group and school sales support", "Seasonal promotion calendar with reporting"],
        channels=["OTAs and online sellers", "Travel agents and wholesalers", "School, corporate and group organisers", "Tour operators packaging park days"],
        coverage=METROS,
        inputs=["Ticket types, dates and restrictions", "Trade rates and redemption process", "Group booking rules and minimums"],
        faqs=[("What do Indian families look for when choosing a theme park?",
               "Typically value for groups, food options, ease of booking and how the park fits into a wider trip. We shape the trade offer around those points."),
              ("How do you handle ticket redemption for Indian agents?",
               "We agree a clear voucher or e-ticket process with you first, so agents can sell with confidence and guests are not turned away.")],
        related=[("Theme park group sales", "/gsa/india/theme-park-group-sales/"), ("Theme park passes for the trade", "/gsa/india/theme-park-passes/"),
                 ("Amusement park representation", "/gsa/india/amusement-park-representation/"), ("Attraction ticket distribution", "/gsa/india/attraction-ticket-distributor/")]),
}


def section_html(slug, d):
    def ul(items):
        return "<ul>" + "".join(f"<li>{escape(i)}</li>" for i in items) + "</ul>"
    related = "".join(f'<a href="{h}">{escape(l)}</a>' for l, h in d["related"])
    return f"""{START}<section class="section gsa-scope" id="commercial-scope"><div class="wrap">
<div class="eyebrow">INDIA MARKET ENTRY / COMMERCIAL SCOPE</div>
<h2>{escape(d['h2'])}</h2><p class="lead">{escape(d['intro'])}</p>
<div class="gsa-scope-grid">
<div><h3>Engagement models</h3>{ul(d['models'])}</div>
<div><h3>Target channels</h3>{ul(d['channels'])}</div>
<div><h3>What we need from you</h3>{ul(d['inputs'])}</div>
</div>
<p class="gsa-scope-coverage"><strong>Coverage:</strong> {escape(d['coverage'])}.</p>
<p class="gsa-scope-related"><strong>Related services:</strong> {related}</p>
</div></section>{END}
"""


def faq_extra(d):
    return "".join(f'<details data-gsa-extra><summary>{escape(q)}</summary><p>{escape(a)}</p></details>' for q, a in d["faqs"])


def update_jsonld(html, d, slug):
    names = {q for q, _ in d["faqs"]}

    def fix(m):
        raw = m.group(1)
        data = json.loads(raw)
        compact = ", " not in raw[:60]
        nodes = data.get("@graph", [data])
        for n in nodes:
            if n.get("@type") == "Service":
                n["provider"] = {"@id": ORG["@id"]}
            if n.get("@type") == "FAQPage":
                n["mainEntity"] = [q for q in n["mainEntity"] if q["name"] not in names] + [
                    {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in d["faqs"]]
        if "@graph" in data and not any(n.get("@id") == ORG["@id"] for n in nodes):
            data["@graph"].append(ORG)
        sep = (",", ":") if compact else (", ", ": ")
        return '<script type="application/ld+json">' + json.dumps(data, ensure_ascii=False, separators=sep) + "</script>"

    return re.sub(r'<script type="application/ld\+json">(.*?)</script>', fix, html, flags=re.S)


def main():
    done = 0
    for slug, d in PAGES.items():
        f = ROOT / "gsa" / "india" / slug / "index.html"
        h = f.read_text(encoding="utf-8")
        h = re.sub(re.escape(START) + r".*?" + re.escape(END) + r"\n?", "", h, flags=re.S)
        h = re.sub(r"<details data-gsa-extra>.*?</details>", "", h, flags=re.S)
        anchor = '<section class="faq section"'
        assert anchor in h, slug
        h = h.replace(anchor, section_html(slug, d) + anchor, 1)
        h = re.sub(r'(<div class="questions">.*?)(</div></div></section>)',
                   lambda m: m.group(1) + faq_extra(d) + m.group(2), h, count=1, flags=re.S)
        h = update_jsonld(h, d, slug)
        f.write_text(h, encoding="utf-8")
        done += 1
    print(f"enriched {done} pages")


if __name__ == "__main__":
    main()
