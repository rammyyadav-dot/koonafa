"""Generate the Gulf representation package hub and market pages ($350 per month each).

Run: python3 scripts/build_gulf_representation.py
Writes static HTML under global/gulf-representation/ and sitemap-gulf-representation.xml.
Styling comes from representation-package.css (shared with the India package page).
"""
import json
from html import escape as e
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://www.koonafa.com"
HUB = "/global/gulf-representation/"
PRICE, TOTAL, CURRENCY = 350, 1050, "USD"
UPDATED = "2026-12-20"
WA = "https://wa.me/919172712982?text="

FOOTER = (ROOT / "components/global-footer.template").read_text().strip()

# Shared audience options for the enquiry form.
AUDIENCES = ["Luxury leisure", "FIT and families", "Groups", "MICE and incentives", "Weddings and celebrations", "Corporate"]
IMG_DUBAI = "/india/media/dmc-dubai-skyline-2000.webp"

MARKETS = [
    {
        "slug": "uae", "name": "UAE", "iso": "AE", "type": "Country", "img": IMG_DUBAI,
        "title": "UAE Representation Package from $350/Month",
        "desc": "Koonafa's UAE representation programme gives hotels, DMCs, airlines and destinations personal buyer introductions, outreach, follow-up and monthly reporting for $350 a month.",
        "em": "UAE travel market", "lead_in": "the UAE",
        "intro": "The UAE is the Gulf's most connected travel marketplace: a major outbound source market, a global aviation hub and the base of many regional DMCs, wholesalers and event agencies. Koonafa gives you a consistent presence across it, from Dubai and Abu Dhabi to Sharjah and Ras Al Khaimah.",
        "cities": [("Dubai", "/global/gulf-representation/dubai/"), ("Abu Dhabi", None), ("Sharjah", None), ("Ras Al Khaimah", None), ("Ajman", None)],
        "segments": [
            ("Outbound tour operators", "Holiday companies packaging Europe, Asia, Africa and the Americas for UAE residents and nationals."),
            ("Luxury and concierge designers", "Private travel designers and family-office concierges selling bespoke, high-value itineraries."),
            ("DMCs, wholesalers and re-sellers", "Regional hubs that contract supply once and resell it across the Middle East and beyond.", "/global/UAE/dmc-representation-middle-east/"),
            ("Corporate travel and MICE agencies", "Travel management companies and event agencies placing meetings, incentives and conferences.", "/global/UAE/hotel-sales-representation-dubai/"),
            ("B2B portals and OTAs", "Platforms and agent-facing portals that add new destinations and inventory."),
            ("Tourism entities and aviation partners", "Government tourism offices, airlines and airports co-marketing routes and destinations.", "/global/UAE/tourism-board-representation-gcc/"),
        ],
        "seasons": [
            ("Jan – Mar", "Winter events and spring planning", "Peak in-destination season for events and exhibitions, plus early contracting for summer family travel."),
            ("Ramadan and Eid", "Festive and family windows", "Dates move each year. Buyers build Eid packages and short breaks well ahead; offers should be ready early."),
            ("Jun – Sep", "Summer outbound peak", "Residents escape the heat. Operators are selling Europe, Asia and Africa and need responsive suppliers."),
            ("Oct – Dec", "Season build and National Day", "Corporate budgets, year-end groups and the 2 December National Day break drive late-year demand."),
        ],
        "notes": [
            ("Relationships come first", "Buyers favour trusted introductions, personal meetings and fast WhatsApp responses over cold pitches."),
            ("A multicultural buyer base", "UAE buyers serve nationals, expatriates and visiting travellers, so offers must work across many guest profiles."),
            ("Halal and family-ready product", "Halal dining, privacy-conscious layouts, prayer facilities and Arabic-friendly collateral signal readiness."),
        ],
        "links": [("UAE hub", "/global/UAE/"), ("Hotel GSA in the UAE", "/global/UAE/hotel-gsa-uae/"), ("Hotel marketing in the UAE", "/global/UAE/hotel-marketing-uae/")],
    },
    {
        "slug": "dubai", "name": "Dubai", "iso": "AE", "type": "City", "img": IMG_DUBAI,
        "title": "Dubai Representation Package from $350/Month",
        "desc": "Koonafa's Dubai representation programme introduces hotels, DMCs and attractions to Dubai's buyers with outreach, follow-up and monthly reporting for $350 a month.",
        "em": "Dubai travel trade", "lead_in": "Dubai",
        "intro": "Dubai concentrates the Gulf's luxury concierges, DMCs, event agencies and international wholesalers in one city. Koonafa works the Dubai trade for you, so decision-makers learn your name before they need your product.",
        "cities": [("Downtown and Business Bay", None), ("Dubai Marina and JBR", None), ("Palm Jumeirah", None), ("DIFC and Jumeirah", None), ("Dubai Silicon Oasis and DWC", None)],
        "segments": [
            ("Luxury concierge and private travel", "Designers who sell ultra-premium, time-poor clients on stays, yachts and experiences."),
            ("Inbound DMCs and wholesalers", "Dubai-based hubs that resell supply to Asia, Europe, Africa and the wider Gulf.", "/global/UAE/dmc-representation-middle-east/"),
            ("Event, MICE and exhibition agencies", "Agencies placing conferences, roadshows, launches and incentives.", "/global/UAE/hotel-sales-representation-dubai/"),
            ("Corporate travel management", "TMCs and corporate desks buying hotels, transfers and ground services.", "/global/UAE/hotel-revenue-management/"),
            ("Expatriate and VFR specialists", "Agencies serving Dubai's large expatriate communities travelling home and onward."),
            ("Hospitality PR and tourism media", "Agencies and publishers who shape how Dubai's trade hears about new products.", "/global/UAE/hospitality-pr-dubai/"),
        ],
        "seasons": [
            ("Jan – Apr", "Peak events season", "Exhibitions and conferences fill the diary. Introductions made now are remembered at spring trade events."),
            ("May – Jun", "Arabian Travel Market window", "The region's trade gathers in Dubai. Pre-event outreach and post-event follow-up create the most conversations."),
            ("Jul – Sep", "Summer outbound", "Dubai-based operators sell outbound programmes and review supplier relationships for the next season."),
            ("Oct – Dec", "Season launch", "Corporate programmes, year-end groups and festive travel are contracted and promoted."),
        ],
        "notes": [
            ("A crowded, fast market", "Buyers receive many pitches. A concise, relevant introduction from a known contact cuts through."),
            ("Meetings matter", "Dubai buyers value face-to-face time. We coordinate calls and in-person meetings around your availability."),
            ("Clear commercial terms win", "Net rates, validity, cancellation and payment terms stated upfront speed decisions."),
        ],
        "links": [("Dubai hospitality hub", "/gsa/uae/dubai/"), ("Hospitality marketing in Dubai", "/global/UAE/hospitality-marketing-dubai/"), ("Tourism marketing in Dubai", "/global/UAE/tourism-marketing-dubai/")],
    },
    {
        "slug": "oman", "name": "Oman", "iso": "OM", "type": "Country", "img": None,
        "title": "Oman Representation Package from $350/Month",
        "desc": "Koonafa's Oman representation programme builds buyer relationships in Muscat and across Oman for hotels, DMCs and destinations, with outreach and reporting for $350 a month.",
        "em": "Omani travel market", "lead_in": "Oman",
        "intro": "Oman is a relationship-led market with growing outbound demand and a strong appetite for quality, authentic and family-oriented travel. Koonafa becomes your local point of contact in Muscat and the wider Omani trade.",
        "cities": [("Muscat", "/gsa/oman/muscat/"), ("Salalah", None), ("Sohar", None), ("Nizwa", None)],
        "segments": [
            ("Outbound tour operators", "Muscat-based operators packaging family and group holidays abroad."),
            ("Travel agencies and ticketing offices", "Established agencies that remain a primary booking route for many Omani travellers."),
            ("Corporate and government travel", "Travel desks serving energy, banking, public-sector and project-related travel."),
            ("Hajj, Umrah and religious travel", "Specialist operators handling pilgrimage and faith-based programmes."),
            ("Luxury and family-office concierge", "Private clients seeking discreet, high-quality international stays."),
            ("Airlines, airports and tourism bodies", "National and regional partners who co-promote routes and destinations.", "/gsa/oman/"),
        ],
        "seasons": [
            ("Nov – Mar", "Peak travel and events", "Cooler months bring corporate activity and leisure travel, with the 18 November National Day break."),
            ("Ramadan and Eid", "Festive travel", "Dates move yearly. Eid holidays are a major driver of family and short-break bookings."),
            ("Jun – Sep", "Summer outbound and Khareef", "Many Omani families travel abroad in summer while Salalah's Khareef draws regional visitors."),
            ("Oct", "Planning window", "Operators finalise winter and year-end programmes and review supplier partners."),
        ],
        "notes": [
            ("Trust is built slowly", "Introductions through a known contact, followed by consistent contact, matter more than volume."),
            ("Family-first product", "Spacious family rooms, privacy, halal dining and kid-friendly activities resonate strongly."),
            ("Arabic and English", "Arabic-friendly collateral and prompt, courteous follow-up improve response."),
        ],
        "links": [("Oman hotel marketing hub", "/oman"), ("Oman GSA hub", "/gsa/oman/"), ("Muscat GSA", "/gsa/oman/muscat/"), ("GCC tourism board representation", "/global/UAE/tourism-board-representation-gcc/")],
    },
    {
        "slug": "qatar", "name": "Qatar", "iso": "QA", "type": "Country", "img": None,
        "title": "Qatar Representation Package from $350/Month",
        "desc": "Koonafa's Qatar representation programme introduces hotels, DMCs, airlines and destinations to Doha's travel buyers with outreach, follow-up and reporting for $350 a month.",
        "em": "Qatari travel market", "lead_in": "Qatar",
        "intro": "Qatar combines high-spending outbound travellers, a global aviation hub in Doha and a thriving events and corporate sector. Koonafa keeps your business visible and in conversation with the buyers who matter.",
        "cities": [("Doha", "/gsa/qatar/doha/"), ("Lusail", None), ("The Pearl", None), ("Al Wakrah", None)],
        "segments": [
            ("Luxury and concierge travel", "Private travel designers serving affluent families and corporate principals."),
            ("Outbound tour operators and agencies", "Doha operators selling Europe, Asia and Africa to residents and nationals."),
            ("Corporate, energy and project travel", "TMCs and corporate desks serving the energy, finance and construction sectors."),
            ("Event, sports and MICE organisers", "Agencies placing conferences, tournaments, incentives and large-scale events."),
            ("Expatriate and VFR specialists", "Agencies serving Qatar's large expatriate communities."),
            ("Airline and tourism partners", "Carriers, airports and tourism bodies co-promoting routes and destinations.", "/gsa/qatar/"),
        ],
        "seasons": [
            ("Oct – Apr", "Events and corporate season", "Cooler months bring conferences, sporting events and exhibitions, with the 18 December National Day."),
            ("Ramadan and Eid", "Festive and family travel", "Dates move yearly. Buyers plan Eid breaks early and favour familiar, responsive suppliers."),
            ("Jun – Sep", "Summer outbound peak", "Families travel abroad to escape the heat. Operators lock in supply for July and August well in advance."),
            ("Q4", "Budget and year-end groups", "Corporate budgets and incentive groups are decided before year-end."),
        ],
        "notes": [
            ("Premium expectations", "Buyers expect polished materials, exact answers and attentive service from first contact."),
            ("A compact, connected trade", "Reputation travels fast. A strong first impression with a few key buyers opens many doors."),
            ("Hub connectivity", "Doha's aviation links make combination itineraries and stopovers a natural selling angle."),
        ],
        "links": [("Qatar hotel marketing hub", "/qatar"), ("Qatar GSA hub", "/gsa/qatar/"), ("Doha GSA", "/gsa/qatar/doha/"), ("GCC tourism board representation", "/global/UAE/tourism-board-representation-gcc/")],
    },
    {
        "slug": "saudi-arabia", "name": "Saudi Arabia", "iso": "SA", "type": "Country", "img": None,
        "title": "Saudi Arabia Representation Package from $350/Month",
        "desc": "Koonafa's Saudi Arabia representation programme introduces hotels, DMCs and destinations to Riyadh, Jeddah and Eastern Province buyers for $350 a month.",
        "em": "Saudi travel market", "lead_in": "Saudi Arabia",
        "intro": "Saudi Arabia is the Gulf's largest outbound market and a fast-evolving tourism economy. Koonafa gives you a steady presence with buyers in Riyadh, Jeddah and the Eastern Province, shaped around how Saudi travel companies actually do business.",
        "cities": [("Riyadh", "/gsa/saudi-arabia/riyadh/"), ("Jeddah", "/gsa/saudi-arabia/jeddah/"), ("Dammam and Khobar", None), ("Madinah and Makkah", None)],
        "segments": [
            ("Outbound tour operators", "Operators packaging family holidays, summer breaks and group travel across the world."),
            ("Luxury and VIP travel", "Concierge and private travel companies serving high-net-worth families."),
            ("Corporate and government travel", "TMCs and corporate desks supporting a large, expanding business sector."),
            ("Hajj, Umrah and religious tourism", "Licensed operators and service providers handling pilgrimage programmes."),
            ("Event, entertainment and MICE agencies", "Agencies placing conferences, incentives, sports and entertainment-linked travel."),
            ("Airlines, airports and tourism authorities", "Partners co-promoting routes and destinations.", "/gsa/saudi-arabia/"),
        ],
        "seasons": [
            ("Ramadan and Eid", "Major travel windows", "Dates move yearly. Eid breaks drive significant family and group travel, planned well ahead."),
            ("Jun – Aug", "Summer outbound peak", "Long school holidays and high temperatures make summer the peak for international travel."),
            ("23 Sep", "National Day", "A holiday period popular for short breaks and festive offers."),
            ("Oct – Mar", "Events and business season", "Domestic events, corporate travel and cooler-weather leisure support strong activity."),
        ],
        "notes": [
            ("Scale and regional variety", "Riyadh, Jeddah and the Eastern Province each have distinct buyers and preferences."),
            ("Compliance matters", "Buyers expect clear licensing, contracting and payment terms and responsive, accountable partners."),
            ("Arabic-first communication", "Arabic collateral and Arabic-speaking contacts materially improve engagement."),
        ],
        "links": [("Saudi Arabia hotel marketing hub", "/saudi-arabia"), ("Saudi Arabia GSA hub", "/gsa/saudi-arabia/"), ("Riyadh GSA", "/gsa/saudi-arabia/riyadh/"), ("Jeddah GSA", "/gsa/saudi-arabia/jeddah/")],
    },
    {
        "slug": "kuwait", "name": "Kuwait", "iso": "KW", "type": "Country", "img": None,
        "title": "Kuwait Representation Package from $350/Month",
        "desc": "Koonafa's Kuwait representation programme builds buyer relationships in Kuwait City for hotels, DMCs and destinations, with outreach and monthly reporting for $350 a month.",
        "em": "Kuwaiti travel market", "lead_in": "Kuwait",
        "intro": "Kuwait has one of the Gulf's most travel-hungry populations, with strong demand for Europe, Asia and regional breaks. Koonafa introduces your business to its operators and agencies and keeps the conversation moving.",
        "cities": [("Kuwait City", None), ("Hawalli and Salmiya", None), ("Farwaniya", None), ("Ahmadi", None)],
        "segments": [
            ("Outbound tour operators", "Operators selling family, honeymoon and group holidays abroad."),
            ("Travel agencies", "Established agencies whose repeat customers rely on trusted recommendations."),
            ("Luxury and VIP travel", "Private travel specialists serving affluent clients and families."),
            ("Corporate and energy-sector travel", "Corporate desks supporting oil, finance and project-related travel."),
            ("Hajj, Umrah and religious travel", "Operators arranging pilgrimage and faith-based journeys."),
            ("Airlines and tourism partners", "Carriers and destination bodies co-marketing routes and holidays.", "/global/UAE/tourism-board-representation-gcc/"),
        ],
        "seasons": [
            ("Ramadan and Eid", "Festive travel", "Dates move yearly. Eid breaks are key moments for family travel."),
            ("25 – 26 Feb", "National and Liberation Days", "A popular long-weekend period for short breaks."),
            ("Jun – Sep", "Summer outbound peak", "Extreme heat sends residents abroad, so operators contract summer supply early."),
            ("Oct – Mar", "Corporate and winter travel", "Business travel and cooler-weather leisure keep the market busy."),
        ],
        "notes": [
            ("Word of mouth is powerful", "Recommendations carry weight. Strong service with early buyers multiplies introductions."),
            ("Short decision chains", "Owner-led agencies decide quickly once trust exists, so prompt, accurate quotes win."),
            ("Arabic and English", "Bilingual materials and attentive follow-up reflect respect for the buyer."),
        ],
        "links": [("Kuwait hotel marketing hub", "/kuwait"), ("GCC tourism board representation", "/global/UAE/tourism-board-representation-gcc/"), ("DMC representation, Middle East", "/global/UAE/dmc-representation-middle-east/"), ("UAE hub", "/global/UAE/")],
    },
    {
        "slug": "bahrain", "name": "Bahrain", "iso": "BH", "type": "Country", "img": None,
        "title": "Bahrain Representation Package from $350/Month",
        "desc": "Koonafa's Bahrain representation programme introduces hotels, DMCs and destinations to Manama's travel trade with outreach, follow-up and monthly reporting for $350 a month.",
        "em": "Bahraini travel market", "lead_in": "Bahrain",
        "intro": "Bahrain is a compact, well-connected market with a lively trade, strong corporate and financial sectors and a cosmopolitan population. Koonafa makes your business a familiar name among its agencies and operators.",
        "cities": [("Manama", None), ("Seef and Juffair", None), ("Riffa", None), ("Muharraq", None)],
        "segments": [
            ("Outbound tour operators", "Operators selling family and group holidays beyond the Gulf."),
            ("Travel agencies", "Long-established agencies with loyal client bases."),
            ("Corporate and financial-sector travel", "Corporate desks supporting banking, finance and professional services."),
            ("Weekend-break and causeway travel specialists", "Agencies serving short breaks within the region, including links with Saudi Arabia."),
            ("Event and motorsport-linked organisers", "Agencies placing hospitality, conferences and sports-linked groups."),
            ("Airlines and tourism partners", "Carriers and destination bodies co-promoting routes and holidays.", "/global/UAE/tourism-board-representation-gcc/"),
        ],
        "seasons": [
            ("Ramadan and Eid", "Festive travel", "Dates move yearly. Eid breaks drive family and short-break bookings."),
            ("16 Dec", "National Day", "A festive holiday period popular for getaways."),
            ("Jun – Sep", "Summer outbound", "Families travel abroad to escape the heat; operators contract supply in advance."),
            ("Oct – Apr", "Events and business season", "Corporate travel, sports events and cooler-weather leisure peak."),
        ],
        "notes": [
            ("A close-knit trade", "Reputation spreads quickly, so consistent, honest service builds momentum."),
            ("Regional links", "Proximity to Saudi Arabia and the wider Gulf creates strong cross-border travel demand."),
            ("Quality over quantity", "A targeted approach to the right 30 buyers beats a broad, unfocused campaign."),
        ],
        "links": [("GCC tourism board representation", "/global/UAE/tourism-board-representation-gcc/"), ("DMC representation, Middle East", "/global/UAE/dmc-representation-middle-east/"), ("Qatar representation package", "/global/gulf-representation/qatar/")],
    },
]
BY_SLUG = {m["slug"]: m for m in MARKETS}

INCLUDED = [
    ("Onboarding and Gulf-readiness review", "A structured session on your business, services and target buyers, plus how your offer lands with Gulf travellers."),
    ("Buyer-facing company profile", "A concise trade profile and agreed sales messaging, including a one-page fact sheet buyers can forward."),
    ("Buyer research and segmentation", "Research into relevant companies, matched to your product, with the right decision-maker identified at each."),
    ("Personalised outreach and introductions", "Tailored email, LinkedIn and phone outreach, with WhatsApp follow-up where buyers prefer it, always relationship-led and compliant."),
    ("Introductory calls and meetings", "We coordinate time zones, diaries and briefing notes so your team walks in prepared."),
    ("Newsletter and social features", "Your business showcased to the Gulf travel trade through Koonafa's trade communications."),
    ("One dedicated e-shot", "Written for the Gulf trade during the initial programme."),
    ("One buyer webinar", "Product training for agents and a direct line to your sales team."),
    ("Enquiry and proposal follow-up", "Prompt chasing, quote and rate-sheet guidance, and tracking from first reply to decision."),
    ("Seasonal selling calendar", "A plan showing when each buyer segment books, including Ramadan, Eid and summer windows."),
    ("Monthly reporting", "Activity, buyer feedback, pipeline status and recommended next steps."),
    ("End-of-quarter review", "A frank look at results, learning and where to focus next."),
]


def url(m=None):
    return HUB if m is None else HUB + m["slug"] + "/"


def wa_link(subject):
    from urllib.parse import quote
    return WA + quote("Hi Koonafa Global, I would like to discuss " + subject + ".")


def benefits(lead):
    items = [
        ("Build consistent awareness", f"Stay visible through a coordinated rhythm of outreach, content and buyer engagement, timed to {lead} booking seasons."),
        ("Reach relevant buyers", "Focus on companies whose clients, budgets and travel patterns genuinely suit your offering, not a mass mailing list."),
        ("Have a Gulf point of contact", "Give buyers a local connection who understands trade expectations and can introduce your team."),
        ("Keep opportunities moving", "Back every introduction with follow-up, proposal tracking and honest buyer feedback so conversations don't go quiet."),
        ("Learn what buyers want", "Understand the questions, objections, price points and programme ideas coming back from the market."),
        ("Extend your team's capacity", "Add part-time representation alongside your existing team, with no regional payroll, office or set-up cost."),
    ]
    return "".join(f'<article class="kg-irp-card"><span class="kg-irp-num" aria-hidden="true">0{i}</span><h3>{e(t)}</h3><p>{e(d)}</p></article>' for i, (t, d) in enumerate(items, 1))


def checklist():
    return "".join(f"<li><strong>{e(t)}.</strong> {e(d)}</li>" for t, d in INCLUDED)


def segments_html(m):
    cards = []
    for seg in m["segments"]:
        title, text = seg[0], seg[1]
        link = f' <a href="{seg[2]}">Learn more</a>' if len(seg) > 2 else ""
        cards.append(f'<article class="kg-irp-card"><h3>{e(title)}</h3><p>{e(text)}{link}</p></article>')
    return "".join(cards)


def seasons_html(m):
    return "".join(f'<article class="kg-irp-card"><p class="kg-irp-step-label kg-irp-label-dark">{e(a)}</p><h3>{e(b)}</h3><p>{e(c)}</p></article>' for a, b, c in m["seasons"])


def cities_html(m):
    items = "".join(f'<li><a href="{u}">{e(n)}</a></li>' if u else f"<li>{e(n)}</li>" for n, u in m["cities"])
    return f'<ul class="kg-irp-cities" aria-label="Priority cities in {e(m["name"])}">{items}</ul>'


def form(package, cities, markets_select=False):
    city_boxes = "".join(f'<label><input type="checkbox" name="cities" value="{e(c, True)}"> {e(c)}</label>' for c in cities)
    aud = "".join(f'<label><input type="checkbox" name="audience" value="{e(a, True)}"> {e(a)}</label>' for a in AUDIENCES)
    market = ""
    legend = "Priority cities"
    if markets_select:
        market = ('<label>Target market<select name="market" required><option value="">Select one</option>'
                  + "".join(f"<option>{e(m['name'])}</option>" for m in MARKETS) + "<option>More than one market</option></select></label>")
        legend = "Priority cities (optional)"
    return f'''<form class="kg-irp-form" data-irp-form data-package="{e(package, True)}" data-price="${PRICE} per month" novalidate>
<div class="kg-irp-fields">
<label>Full name<input name="name" required autocomplete="name"></label>
<label>Job title<input name="role" autocomplete="organization-title"></label>
<label>Company name<input name="company" required autocomplete="organization"></label>
<label>Website<input name="website" type="url" placeholder="https://" autocomplete="url"></label>
<label>Work email<input name="email" type="email" required autocomplete="email"></label>
<label>WhatsApp number<input name="phone" type="tel" autocomplete="tel"></label>
<label>Business type<select name="type" required><option value="">Select one</option><option>Hotel or resort</option><option>DMC</option><option>Airline</option><option>Tourism board or destination</option><option>Attraction or experience</option><option>Cruise or transport</option><option>Other</option></select></label>
<label>Destination or country<input name="destination" required></label>
{market}
</div>
<fieldset><legend>{legend}</legend><div class="kg-irp-checks">{city_boxes}</div></fieldset>
<fieldset><legend>Main audience</legend><div class="kg-irp-checks">{aud}</div></fieldset>
<label>What would you like to achieve?<textarea name="goal" rows="4"></textarea></label>
<button class="kg-irp-btn kg-irp-btn-gold" type="submit">Prepare my representation enquiry</button>
<p class="kg-irp-fine kg-irp-fine-dark" data-irp-status role="status" aria-live="polite">Opens an editable WhatsApp draft. Nothing is sent automatically.</p>
</form>'''


def faq_items(name, lead_in, extra=None):
    items = [
        (f"What does semi-representation in {name} mean?", f"It is part-time, relationship-led representation. Koonafa acts as your point of contact in {lead_in}: researching relevant buyers, introducing your business, following up enquiries and reporting monthly, while your own team handles contracting, pricing and delivery."),
        ("How much does it cost, and is there a minimum term?", f"${PRICE} per month with an initial three-month term, a total of ${TOTAL}. After the first quarter we review results together and agree whether to continue, adjust the scope or pause."),
        ("Do you guarantee bookings or revenue?", "No. We set working targets for introductions and qualified enquiries, but results depend on buyer demand, product fit, seasonality, availability and how quickly your team responds. Gulf trade relationships typically build over more than one booking season."),
        ("What do you need from us?", "Your website and brochure, net rates or rate guidance, sample itineraries, high-resolution images, a named contact who can answer buyers within one working day, and clarity on payment terms, commissions and cancellation policy."),
        ("Can we add other cities, markets or activity?", "Yes. Additional markets, a roadshow, a familiarisation trip or trade-show participation are scoped and quoted separately, so you only pay for activity you have approved. Each Gulf market is its own programme at the same monthly rate."),
        ("How do you handle buyer data and outreach compliance?", "Outreach is personal, relevant and relationship-led. We respect opt-outs, use business contact details responsibly and follow applicable data-protection and messaging rules in each market."),
    ]
    if extra:
        items.insert(1, extra)
    return items


def schema(m, faqs):
    page_url = BASE + (url(m) if m else HUB)
    name = (m["name"] + " " if m else "Gulf ") + "Representation Package"
    countries = ["United Arab Emirates", "Oman", "Qatar", "Saudi Arabia", "Kuwait", "Bahrain"]
    area = ({"@type": m["type"], "name": m["name"]} if m else [{"@type": "Country", "name": c} for c in countries])
    if m and m["type"] == "City":
        area["containedInPlace"] = {"@type": "Country", "name": "United Arab Emirates"}
    elif m:
        area["identifier"] = m["iso"]
    crumbs = [("Home", BASE + "/"), ("Global", BASE + "/global")]
    if m:
        crumbs += [("Gulf representation package", BASE + HUB), (m["name"], page_url)]
    else:
        crumbs += [("Gulf representation package", page_url)]
    graph = [
        {"@type": "Organization", "@id": BASE + "/global#organization", "name": "Koonafa Global", "url": BASE + "/global", "email": "Hello@koonafa.com", "logo": BASE + "/favicon.svg", "image": BASE + "/og-image.jpg"},
        {"@type": "WebPage", "@id": page_url + "#webpage", "url": page_url, "name": (m["title"] if m else "Gulf Representation Packages from $350/Month"), "inLanguage": "en", "isPartOf": {"@id": BASE + "/global#organization"}, "breadcrumb": {"@id": page_url + "#breadcrumbs"}, "dateModified": UPDATED, "about": {"@id": page_url + "#service"}},
        {"@type": "BreadcrumbList", "@id": page_url + "#breadcrumbs", "itemListElement": [{"@type": "ListItem", "position": i, "name": n, "item": u} for i, (n, u) in enumerate(crumbs, 1)]},
        {"@type": "Service", "@id": page_url + "#service", "name": name, "serviceType": "Travel trade representation", "url": page_url,
         "description": "Part-time, relationship-led sales and marketing representation: onboarding, buyer research, personalised outreach, introductions, one e-shot, one buyer webinar, enquiry follow-up and monthly reporting.",
         "provider": {"@id": BASE + "/global#organization"}, "areaServed": area,
         "audience": {"@type": "BusinessAudience", "name": "Hotels, DMCs, airlines, attractions and tourism boards seeking Gulf travel trade buyers"},
         "offers": {"@type": "Offer", "priceCurrency": CURRENCY, "price": str(PRICE), "url": page_url + "#enquiry",
                    "priceSpecification": {"@type": "UnitPriceSpecification", "price": str(PRICE), "priceCurrency": CURRENCY, "billingDuration": "P1M", "unitCode": "MON"},
                    "description": f"Initial three-month programme (USD {TOTAL:,} in total). Paid advertising, travel, familiarisation visits and trade-show participation are quoted separately."}},
        {"@type": "FAQPage", "@id": page_url + "#questions", "isPartOf": {"@id": page_url + "#webpage"},
         "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faqs]},
    ]
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False).replace("<", "\\u003c")


def head(title, desc, path, img, sch):
    canon = BASE + path
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc, True)}">
<meta name="robots" content="index,follow,max-image-preview:large,max-snippet:-1,max-video-preview:-1">
<link rel="canonical" href="{canon}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Koonafa Global">
<meta property="og:title" content="{e(title, True)}">
<meta property="og:description" content="{e(desc, True)}">
<meta property="og:url" content="{canon}">
<meta property="og:image" content="{BASE}/og-image.jpg">
<meta property="og:image:alt" content="Koonafa Global hospitality and tourism">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title, True)}">
<meta name="twitter:description" content="{e(desc, True)}">
<meta name="twitter:image" content="{BASE}/og-image.jpg">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="stylesheet" href="/koonafa-brand-tokens.css">
<link rel="stylesheet" href="/representation-package.css">
<link rel="stylesheet" href="/site-accessibility.css">
<link rel="stylesheet" href="/global-footer.css">
<script defer src="/representation-package.js"></script>
<script type="application/ld+json">{sch}</script>
</head>
<body class="kg-irp">
<a class="kg-irp-skip" href="#main">Skip to content</a>
<main id="main" tabindex="-1">
'''


def hero(kicker, h1_pre, h1_em, hook, lede, img):
    image = (f'<img class="kg-irp-hero-img" src="{img}" alt="" width="2000" height="1069" fetchpriority="high" decoding="async">' if img else "")
    return f'''<section class="kg-irp-hero{"" if img else " kg-irp-hero-plain"}" aria-labelledby="irp-title">
{image}
<div class="kg-irp-wrap kg-irp-hero-body">
<p class="kg-irp-kicker kg-irp-kicker-light">{e(kicker)}</p>
<h1 id="irp-title">{e(h1_pre)} <em>{e(h1_em)}</em></h1>
<p class="kg-irp-hook">{e(hook)}</p>
<p class="kg-irp-lede">{e(lede)}</p>
<p class="kg-irp-price-chip"><strong>${PRICE}</strong> per month <span>Initial three-month programme</span></p>
<div class="kg-irp-actions"><a class="kg-irp-btn kg-irp-btn-gold" href="#enquiry">Arrange an introductory call</a><a class="kg-irp-btn kg-irp-btn-ghost" href="#included">Explore what's included</a></div>
</div>
</section>
'''


def crumbs(items):
    out = '<nav class="kg-irp-crumbs kg-irp-wrap" aria-label="Breadcrumb"><a href="/">Home</a> <span aria-hidden="true">/</span> <a href="/global">Global</a>'
    for label, href in items:
        out += ' <span aria-hidden="true">/</span> ' + (f'<a href="{href}">{e(label)}</a>' if href else f'<span aria-current="page">{e(label)}</span>')
    return out + "</nav>\n"


def common_middle(scope, name, lead_in):
    """Sections shared by hub and market pages: fit, benefits, included."""
    return f'''<section class="kg-irp-section" id="fit" aria-labelledby="fit-title">
<div class="kg-irp-wrap kg-irp-split">
<div>
<p class="kg-irp-kicker">Who this is for</p>
<h2 id="fit-title">Ready to invest in growing your {e(scope)} business?</h2>
<p>This programme is for established hotels, resorts, DMCs, airlines, attractions and destination bodies that want an active, ongoing presence with {e(lead_in)} travel buyers, without opening an office or hiring a dedicated regional team.</p>
<p>We shape the approach around your priorities: luxury leisure, family holidays, groups, MICE and incentives, celebrations and weddings, or corporate travel.</p>
<a class="kg-irp-link" href="#enquiry">Discuss your goals →</a>
</div>
<div class="kg-irp-card kg-irp-card-tint">
<h3>It's a good fit if you:</h3>
<ul class="kg-irp-ticks">
<li>Have a clear product, competitive net rates and a reliable delivery team.</li>
<li>Want relationships with tour operators, DMCs, wholesalers and event planners in the Gulf.</li>
<li>Need consistent outreach alongside your existing sales activity.</li>
<li>Can provide strong imagery, sample itineraries and clear commercial terms.</li>
<li>Can respond to enquiries promptly, ideally within one working day, and by WhatsApp as well as email.</li>
<li>Are ready to build relationships over several seasons rather than expect overnight volume.</li>
</ul>
</div>
</div>
</section>
<section class="kg-irp-section kg-irp-section-ivory" id="benefits" aria-labelledby="benefits-title">
<div class="kg-irp-wrap">
<p class="kg-irp-kicker">The benefits</p>
<h2 id="benefits-title">Become a familiar name with the buyers you want to reach</h2>
<div class="kg-irp-grid kg-irp-grid-3">{benefits(lead_in + "'s")}</div>
</div>
</section>
<section class="kg-irp-section" id="included" aria-labelledby="included-title">
<div class="kg-irp-wrap kg-irp-split kg-irp-split-wide">
<div>
<p class="kg-irp-kicker">What is included</p>
<h2 id="included-title">Personal introductions backed by practical support</h2>
<p>Your agreed three-month programme includes everything on this list. The emphasis is on representing your business and building trade relationships, with promotional activity supporting that work.</p>
<div class="kg-irp-callout"><strong>The Gulf-ready difference.</strong> Before outreach begins, we review your offer through a Gulf buyer's eyes: halal dining, family privacy, prayer facilities, Arabic-friendly materials, Ramadan and Eid offers, and clear payment and cancellation terms.</div>
<a class="kg-irp-btn" href="#enquiry">Talk through your representation plan</a>
</div>
<ol class="kg-irp-checklist">{checklist()}</ol>
</div>
</section>
'''


def journey():
    return '''<section class="kg-irp-dark" id="journey" aria-labelledby="journey-title">
<div class="kg-irp-wrap">
<p class="kg-irp-kicker kg-irp-kicker-light">Your first three months</p>
<h2 id="journey-title">A clear starting point for building your market presence</h2>
<div class="kg-irp-grid kg-irp-grid-3">
<article class="kg-irp-step"><p class="kg-irp-step-label">Month 1</p><h3>Position and introduce</h3><p>We get to know your business, agree your ideal buyers and cities, prepare your Gulf profile and begin personalised outreach.</p></article>
<article class="kg-irp-step"><p class="kg-irp-step-label">Month 2</p><h3>Engage and showcase</h3><p>We develop buyer conversations, arrange introductions and showcase your offer through the agreed e-shot and buyer webinar.</p></article>
<article class="kg-irp-step"><p class="kg-irp-step-label">Month 3</p><h3>Follow up and develop</h3><p>We follow up interested buyers and proposals, gather feedback and review where to focus next, including a plan for month four onwards.</p></article>
</div>
<p class="kg-irp-dark-note">Our proposed outreach plan covers <strong>30 relevant buyer companies per month</strong>, alongside follow-up with earlier contacts. Outreach activity is separate from confirmed introductions or qualified enquiries.</p>
<h3 class="kg-irp-subhead kg-irp-subhead-light">Working targets for the first quarter</h3>
<div class="kg-irp-stats"><div class="kg-irp-stat"><strong>18–24</strong><span>Relevant buyer introductions</span></div><div class="kg-irp-stat"><strong>8–12</strong><span>Qualified enquiries</span></div></div>
<p class="kg-irp-fine">A qualified enquiry is a distinct, genuine potential requirement with enough information, such as dates, group size, purpose and indicative budget, for your team to assess suitability. Targets depend on buyer demand, product fit, seasonality, availability and responsiveness. They are not guaranteed bookings or revenue.</p>
</div>
</section>
'''


def investment(label):
    return f'''<section class="kg-irp-section kg-irp-section-ivory" id="investment" aria-labelledby="investment-title">
<div class="kg-irp-wrap kg-irp-split">
<div>
<p class="kg-irp-kicker">Investment</p>
<h2 id="investment-title">{e(label)} semi representation for ${PRICE} per month</h2>
<p>This covers the representation and promotional activities outlined above, with the final scope confirmed before we start.</p>
<ul class="kg-irp-ticks">
<li>Paid advertising, travel, familiarisation visits, trade-show participation (for example Arabian Travel Market) and additional campaigns are quoted separately and require your agreement.</li>
<li>Any applicable taxes, such as VAT where relevant, and any booking commission arrangements are confirmed in the written proposal.</li>
<li>Each Gulf market is its own programme at ${PRICE} per month. If you want several markets, we will scope a combined plan with you.</li>
</ul>
</div>
<aside class="kg-irp-price-card" aria-label="Pricing summary">
<p class="kg-irp-kicker kg-irp-kicker-light">{e(label)} semi representation</p>
<p class="kg-irp-price"><strong>${PRICE}</strong><span>per month</span></p>
<dl>
<div><dt>Initial term</dt><dd>Three months</dd></div>
<div><dt>Total initial investment</dt><dd>${TOTAL:,}</dd></div>
<div><dt>Outreach</dt><dd>30 buyer companies a month</dd></div>
<div><dt>Included activity</dt><dd>1 e-shot · 1 webinar</dd></div>
</dl>
<a class="kg-irp-btn kg-irp-btn-gold" href="#enquiry">Arrange a call with our Gulf desk</a>
</aside>
</div>
</section>
'''


def faq_section(faqs):
    items = "".join(f'<details class="kg-irp-q"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in faqs)
    return f'''<section class="kg-irp-section kg-irp-section-ivory" id="faq" aria-labelledby="faq-title">
<div class="kg-irp-wrap kg-irp-narrow">
<p class="kg-irp-kicker">Questions</p>
<h2 id="faq-title">Frequently asked questions</h2>
{items}
</div>
</section>
'''


def note_and_form(package, cities, markets_select=False):
    return f'''<section class="kg-irp-section" id="note" aria-labelledby="note-title">
<div class="kg-irp-wrap kg-irp-narrow kg-irp-noteblock">
<p class="kg-irp-kicker">A personal introduction from our Gulf desk</p>
<h2 id="note-title">Let us understand what growth looks like for you</h2>
<p>You've put a lot into building your business. Getting the right Gulf buyers to understand what makes you special takes time, consistency and personal conversations.</p>
<p>We'd love to hear where you want to grow, who you'd like to work with and what support would make a difference. We can then agree a practical starting point that works for your team.</p>
<p class="kg-irp-sign">Koonafa Gulf Representation Desk<br><span>Koonafa Global</span></p>
<a class="kg-irp-btn" href="#enquiry">Book a catch-up with our Gulf desk</a>
</div>
</section>
<section class="kg-irp-section kg-irp-section-ivory" id="enquiry" aria-labelledby="enquiry-title">
<div class="kg-irp-wrap kg-irp-split kg-irp-split-form">
<div>
<p class="kg-irp-kicker">Enquiry form</p>
<h2 id="enquiry-title">Tell us about your business</h2>
<p>Share a few details and our Gulf desk will be in touch to arrange an introductory conversation.</p>
<ul class="kg-irp-ticks"><li>${PRICE} per month, initial three-month programme</li><li>Final scope agreed before we start</li></ul>
<p>Prefer to talk now? <a href="{wa_link("the " + package)}">WhatsApp Koonafa</a> or email <a href="mailto:Hello@koonafa.com?subject={package.replace(" ", "%20")}%20enquiry">Hello@koonafa.com</a>.</p>
</div>
{form(package, cities, markets_select)}
</div>
</section>
'''


def closing(label):
    return f'''<section class="kg-irp-closing" aria-labelledby="closing-title">
<div class="kg-irp-wrap kg-irp-closing-inner">
<div><h2 id="closing-title">Ready to build a stronger <em>{e(label)} presence?</em></h2><p>Let's talk about your business, your ideal buyers and how we could support your next stage of growth.</p></div>
<div class="kg-irp-closing-cta"><p class="kg-irp-price-chip"><strong>${PRICE}</strong> per month <span>Initial three-month programme</span></p><a class="kg-irp-btn kg-irp-btn-gold" href="#enquiry">Arrange your introductory call</a></div>
</div>
</section>
</main>

{FOOTER}
</body>
</html>
'''


def market_page(m):
    package = f"{m['name']} representation package"
    other = [x for x in MARKETS if x["slug"] != m["slug"]]
    faqs = faq_items(m["name"], m["lead_in"], (f"Which {m['name']} cities and buyers do you cover?", f"Outreach focuses on the buyers best matched to your product, typically in {', '.join(c for c, _ in m['cities'][:-1])} and {m['cities'][-1][0]}, across the segments shown on this page."))
    html = head(m["title"], m["desc"], url(m), m["img"], schema(m, faqs))
    html += hero(f"{m['name']} Semi Representation", "Build your presence in the", m["em"],
                 f"You know your destination. We help more of the right {m['name']} buyers get to know your business.",
                 m["intro"], m["img"])
    html += crumbs([("Gulf representation package", HUB), (m["name"], None)])
    html += common_middle(m["name"], m["name"], m["lead_in"])
    html += f'''<section class="kg-irp-section kg-irp-section-ivory" id="buyers" aria-labelledby="buyers-title">
<div class="kg-irp-wrap">
<p class="kg-irp-kicker">Who we introduce you to</p>
<h2 id="buyers-title">The {e(m["name"])} buyers that matter for your product</h2>
<p class="kg-irp-intro">The Gulf trade is relationship-driven. We map your offer to the segments most likely to buy it and approach each in the way it prefers to work.</p>
<div class="kg-irp-grid kg-irp-grid-3">{segments_html(m)}</div>
<h3 class="kg-irp-subhead">Where we focus</h3>
{cities_html(m)}
<p class="kg-irp-note">Cities are prioritised by where your best-fit buyers are concentrated, and agreed with you at onboarding.</p>
</div>
</section>
'''
    html += journey()
    html += f'''<section class="kg-irp-section" id="calendar" aria-labelledby="calendar-title">
<div class="kg-irp-wrap">
<p class="kg-irp-kicker">{e(m["name"])} market intelligence</p>
<h2 id="calendar-title">Time your outreach to how {e(m["name"])} books</h2>
<p class="kg-irp-intro">Gulf buyers contract months ahead of travel. Typical patterns, which we refine for each segment and your product, look like this:</p>
<div class="kg-irp-grid kg-irp-grid-4">{seasons_html(m)}</div>
<p class="kg-irp-note">Ramadan and Eid dates move each year, so we plan your calendar against the current year's dates.</p>
<h3 class="kg-irp-subhead">What {e(m["name"])} buyers expect</h3>
<div class="kg-irp-grid kg-irp-grid-3">{"".join(f'<article class="kg-irp-card"><h3>{e(t)}</h3><p>{e(d)}</p></article>' for t, d in m["notes"])}</div>
</div>
</section>
'''
    html += investment(m["name"])
    other_links = " · ".join(f'<a href="{url(x)}">{e(x["name"])}</a>' for x in other)
    local = " · ".join(f'<a href="{u}">{e(t)}</a>' for t, u in m["links"])
    html += f'''<section class="kg-irp-section" id="beyond" aria-labelledby="beyond-title">
<div class="kg-irp-wrap">
<p class="kg-irp-kicker">Exclusivity and wider representation</p>
<h2 id="beyond-title">A plan built around your business</h2>
<div class="kg-irp-grid kg-irp-grid-2">
<article class="kg-irp-card"><h3>Destination exclusivity</h3><p>We can discuss exclusivity for your destination, subject to availability and an agreed scope. We'll clarify the market, product category and any existing relationships before making a commitment.</p><p>{local}</p></article>
<article class="kg-irp-card"><h3>Looking at other Gulf markets?</h3><p>Each market is its own ${PRICE} programme, with buyers, seasons and customs of its own. Explore: {other_links}. Our <a href="{HUB}">Gulf overview</a> compares them side by side. You can also see our <a href="/india/representation-package/">India representation package</a>.</p></article>
</div>
<div class="kg-irp-actions"><a class="kg-irp-btn" href="#enquiry">Explore your target markets</a></div>
</div>
</section>
'''
    html += faq_section(faqs)
    html += note_and_form(package, [c for c, _ in m["cities"]])
    html += closing(m["name"])
    return html


def hub_page():
    faqs = faq_items("the Gulf", "the Gulf", ("Which Gulf markets are available?", "UAE, Dubai, Oman, Qatar, Saudi Arabia, Kuwait and Bahrain. Each is its own programme at the same monthly rate, with its own buyers, seasons and customs."))
    title = "Gulf Representation Packages from $350/Month | Koonafa Global"
    desc = "Koonafa's Gulf representation programme covers the UAE, Dubai, Oman, Qatar, Saudi Arabia, Kuwait and Bahrain: personal buyer introductions, outreach and reporting for $350 a month per market."
    html = head(title, desc, HUB, None, schema(None, faqs))
    html += hero("Gulf Semi Representation", "Build your presence across the", "Gulf travel market",
                 "You know your destination. We help more of the right Gulf buyers get to know your business.",
                 "Koonafa's Gulf representation programme gives hotels, DMCs, airlines, attractions and tourism boards consistent sales and marketing support in the region's most valuable source markets. Choose one market or build a presence across several: UAE, Dubai, Oman, Qatar, Saudi Arabia, Kuwait and Bahrain.",
                 None)
    html += crumbs([("Gulf representation package", None)])
    cards = ""
    for m in MARKETS:
        cities = ", ".join(c for c, _ in m["cities"][:3])
        cards += (f'<article class="kg-irp-card"><p class="kg-irp-step-label kg-irp-label-dark">${PRICE} per month</p><h3>{e(m["name"])}</h3>'
                  f'<p>{e(m["intro"].split(". ")[0])}.</p><p class="kg-irp-note">Focus: {e(cities)}</p>'
                  f'<a class="kg-irp-link" href="{url(m)}">{e(m["name"])} representation package →</a></article>')
    html += f'''<section class="kg-irp-section kg-irp-section-ivory" id="markets" aria-labelledby="markets-title">
<div class="kg-irp-wrap">
<p class="kg-irp-kicker">Choose your market</p>
<h2 id="markets-title">One programme for every Gulf market</h2>
<p class="kg-irp-intro">The same proven approach, tuned to each market's buyers, calendar and customs. Each programme is ${PRICE} per month with an initial three-month term.</p>
<div class="kg-irp-grid kg-irp-grid-3">{cards}</div>
</div>
</section>
'''
    html += common_middle("Gulf", "Gulf", "Gulf")
    html += journey()
    html += investment("Gulf")
    html += faq_section(faqs)
    html += note_and_form("Gulf representation package", ["UAE", "Dubai", "Oman", "Qatar", "Saudi Arabia", "Kuwait", "Bahrain"], True)
    html += closing("Gulf")
    return html


def write(path, html):
    out = ROOT / path.strip("/") / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")


def main():
    write(HUB, hub_page())
    for m in MARKETS:
        write(url(m), market_page(m))
    urls = [HUB] + [url(m) for m in MARKETS]
    (ROOT / "sitemap-gulf-representation.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{BASE}{u}</loc><lastmod>{UPDATED}</lastmod></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    print(f"Gulf representation: hub + {len(MARKETS)} market pages")


if __name__ == "__main__":
    main()
