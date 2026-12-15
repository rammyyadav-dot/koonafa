#!/usr/bin/env python3
"""Enrich <head> metadata (title, description, keywords, Open Graph, Twitter,
geo tags) for the Dubai GSA hub, its service pages, the Dubai reference
guides and the GSA / UAE navigation pages.

Idempotent: re-running replaces the same tags. Run from the repo root:
    python3 scripts/enrich_dubai_gsa_meta.py
"""
import html
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.koonafa.com"
BRAND = "Koonafa Global"

IMAGES = {
    "dubai2": ("Dubai GSA Image 2.jpg", 1400, 867,
               "Dubai skyline with Burj Khalifa and Downtown towers at sunrise"),
    "dubai3": ("Dubai GSA Image 3.jpg", 639, 360,
               "Waterfront promenade and towers in Dubai Marina"),
    "dubai7": ("Dubai GSA Image 7.jpg", 540, 360,
               "Aerial view of Palm Jumeirah, Dubai"),
    "hub": ("Dubai GSA Image 2.jpg", 1400, 867,
            "Dubai skyline with Burj Khalifa and Downtown towers at sunrise"),
    "og": ("og-image.jpg", 1200, 630, "Koonafa Global hospitality and tourism representation"),
}

BASE_KW = ["Dubai GSA", "UAE travel trade", "Koonafa Global"]

# slug -> (title base, description, extra keywords, image key)
# Title gets " | Koonafa Global" appended (kept <= 60 chars in total).
SERVICES = {
    "air-freight-forwarder-network-dubai": (
        "Air Freight Forwarder Network Dubai",
        "Build an air freight forwarder network in Dubai. Match carrier capacity, lanes and commodities to forwarders that can tender volume at DXB and DWC.",
        ["air freight forwarders Dubai", "cargo sales UAE", "DXB cargo", "forwarder network"], "dubai2"),
    "aircraft-leasing-management-dubai": (
        "Aircraft Leasing & ACMI Management Dubai",
        "Scope aircraft leasing and ACMI management in Dubai: who tracks acceptance, records and return milestones, and how lessors and operators stay aligned.",
        ["aircraft leasing Dubai", "ACMI", "wet lease", "lease management UAE"], "dubai2"),
    "airline-bsp-consolidation-dubai": (
        "Airline BSP Consolidation Dubai",
        "Plan airline BSP consolidation in Dubai through the carrier's authorised settlement and agency structure, with clear approvals and reporting lines.",
        ["BSP Dubai", "IATA BSP UAE", "airline settlement", "agency consolidation"], "dubai2"),
    "airline-gsa": (
        "Airline GSA Representation Dubai",
        "Appoint a passenger airline GSA in Dubai. Define routes, fare authority and agreed points of sale, then activate UAE agencies and corporate accounts.",
        ["airline GSA Dubai", "passenger GSA UAE", "airline representation Dubai", "GSA appointment"], "dubai2"),
    "airline-offline-sales-representation-dubai": (
        "Airline Offline Sales Representation Dubai",
        "Offline airline sales representation in Dubai: focus on the routings UAE agencies can sell and service, with account plans, visits and KPI reporting.",
        ["offline airline sales Dubai", "airline sales representative UAE", "agency sales visits"], "dubai2"),
    "airport-ground-handling-supervision-dubai": (
        "Airport Ground Handling Supervision Dubai",
        "Scope airport ground handling supervision in Dubai around measurable delivery at the station: service levels, reporting, escalation and carrier oversight.",
        ["ground handling Dubai", "station supervision DXB", "airline station management"], "dubai2"),
    "bedbank-b2b-distribution-dubai": (
        "Bedbank B2B Distribution Dubai",
        "Grow bedbank B2B distribution in Dubai. Define where wholesale inventory can be resold, then onboard UAE agencies, TMCs and tour operators.",
        ["bedbank Dubai", "B2B hotel distribution UAE", "wholesale hotel inventory", "bedbank sales"], "dubai2"),
    "boutique-hotel-representation-dubai": (
        "Boutique Hotel Representation Dubai",
        "Boutique hotel representation in Dubai that leads with design identity and distinctive guest experience, reaching luxury advisors and travel trade buyers.",
        ["boutique hotel representation Dubai", "independent hotel sales UAE", "luxury travel advisors"], "dubai2"),
    "branded-residences-marketing-dubai": (
        "Branded Residences Marketing Dubai",
        "Market branded residences in Dubai with a brief that separates the hospitality story from the developer's approved sales information for trade partners.",
        ["branded residences Dubai", "residence marketing UAE", "hospitality real estate marketing"], "dubai3"),
    "cargo-gssa": (
        "Cargo GSA Dubai",
        "Appoint a cargo GSSA in Dubai. Start from usable capacity, commodity restrictions and shipment cut-offs by lane at DXB and DWC, then sell to forwarders.",
        ["cargo GSA Dubai", "cargo GSSA UAE", "air cargo sales agent", "DXB DWC cargo"], "dubai2"),
    "chauffeur-service-representation-dubai": (
        "Chauffeur Service Representation Dubai",
        "Represent chauffeur and luxury mobility services in Dubai with an accurate service menu for hotels, TMCs and concierges handling repeat bookings.",
        ["chauffeur representation Dubai", "luxury transfers UAE", "ground transport sales"], "dubai2"),
    "convention-bureau-representation-dubai": (
        "Convention Bureau Representation Dubai",
        "Convention bureau representation in Dubai: target associations and planners whose event needs fit your destination's capacity, venues and bid process.",
        ["convention bureau Dubai", "association events UAE", "MICE destination marketing", "event bids"], "dubai3"),
    "corporate-tmc-representation-dubai": (
        "Corporate TMC Representation Dubai",
        "Win corporate travel volume in Dubai. TMC representation targets organisations whose travel patterns and servicing model fit the provider.",
        ["corporate TMC Dubai", "corporate travel UAE", "managed travel representation"], "dubai3"),
    "cruise-line-gsa-dubai": (
        "Cruise Line GSA Dubai",
        "Cruise line GSA in Dubai: set the inventory window, train advisors on the right itineraries and activate UAE agencies and group buyers.",
        ["cruise GSA Dubai", "cruise sales UAE", "cruise line representation", "cruise advisors"], "dubai2"),
    "dmc-representation": (
        "B2B DMC Representation Dubai",
        "B2B DMC representation in Dubai: plan outbound trade outreach, clear account ownership and reporting so UAE buyers can quote and book your programmes.",
        ["DMC representation Dubai", "B2B DMC sales UAE", "destination management company", "trade distribution"], "dubai3"),
    "dubai-airline-agency-fare-rollout": (
        "Dubai Airline Agency Fare Rollout",
        "Plan an airline agency fare rollout in Dubai as a launch task: approvals, release dates, distribution controls and agency communications.",
        ["airline fare rollout", "agency fares Dubai", "airline distribution UAE", "fare filing"], "dubai2"),
    "dubai-charter-flight-quote-specification": (
        "Dubai Charter Flight Quote Specification",
        "Write a charter flight brief that gets usable quotes in Dubai: routing, repositioning, schedule flexibility and aircraft needs before you approach brokers.",
        ["charter flight quote Dubai", "charter broker brief", "private aviation UAE"], "dubai7"),
    "dubai-gsa-territory-and-account-exclusions": (
        "Dubai GSA Territory & Account Exclusions",
        "Define a Dubai GSA territory and account exclusion schedule: reserve direct accounts, give the GSA clear prospecting rights and avoid channel conflict.",
        ["GSA territory", "account exclusions", "GSA agreement Dubai", "channel conflict"], "dubai2"),
    "e-commerce-air-cargo-gssa-dubai": (
        "E-Commerce Air Cargo GSSA Dubai",
        "E-commerce air cargo GSSA in Dubai: turn peak parcel demand into realistic daily booking forecasts with forwarders and platforms using DXB and DWC.",
        ["e-commerce cargo Dubai", "air cargo GSSA", "parcel airfreight UAE", "cargo forecasting"], "dubai2"),
    "expedition-cruise-gsa-dubai": (
        "Expedition Cruise GSA Dubai",
        "Expedition cruise GSA in Dubai: brief UAE advisors on remote embarkation, voyage suitability and inclusions so high-value clients are matched correctly.",
        ["expedition cruise Dubai", "polar cruise sales UAE", "luxury cruise advisors"], "dubai2"),
    "f-b-culinary-tourism-representation-dubai": (
        "Culinary Tourism Representation Dubai",
        "Culinary tourism representation in Dubai: package bookable dining and food experiences with confirmed dates for UAE agencies, DMCs and concierges.",
        ["culinary tourism Dubai", "food tourism UAE", "dining experiences trade", "F&B representation"], "dubai2"),
    "fam-trip-management-agency-dubai": (
        "Fam Trip Management Agency Dubai",
        "Fam trip management for Dubai: select the right advisors, design the itinerary and follow up so familiarisation visits turn into quoted bookings.",
        ["fam trip Dubai", "familiarisation trips UAE", "travel advisor fam", "trade hosting"], "dubai2"),
    "golf-resort-representation-dubai": (
        "Golf Resort Representation Dubai",
        "Golf resort representation in Dubai: combine room inventory with real tee-time controls and sell packages to golf tour operators and UAE travel agencies.",
        ["golf resort Dubai", "golf tourism representation", "golf tour operators", "tee time packages"], "dubai2"),
    "helicopter-charter-representation-dubai": (
        "Helicopter Charter Representation Dubai",
        "Helicopter charter representation in Dubai: a clear process for passenger, landing-site and schedule enquiries from hotels, concierges and agencies.",
        ["helicopter charter Dubai", "private helicopter UAE", "aviation experiences", "VIP transfers"], "dubai7"),
    "hotel-consortia-rfp-management-dubai": (
        "Hotel Consortia & Corporate RFP Dubai",
        "Manage hotel consortia and corporate RFPs in Dubai: consistent contracted terms, reliable availability and clear response ownership across stay periods.",
        ["hotel RFP Dubai", "hotel consortia", "corporate rates UAE", "RFP management"], "dubai2"),
    "hotel-representation": (
        "Luxury Hotel Representation Dubai",
        "Luxury hotel sales representation in Dubai and the UAE: engage premium travel advisors, showcase stay differentiation and qualify sellers who convert.",
        ["luxury hotel representation Dubai", "hotel sales UAE", "hotel GSA", "premium travel advisors"], "dubai2"),
    "international-tourism-pr-agency-dubai": (
        "Travel Trade PR Agency Dubai",
        "Travel trade and tourism PR from Dubai: earned-media narratives, spokesperson themes and trade messaging for destinations, hotels and airlines.",
        ["tourism PR Dubai", "travel PR agency UAE", "destination communications", "trade media"], "dubai2"),
    "island-resort-representation-dubai": (
        "Island Resort Representation Dubai",
        "Island resort representation in Dubai: sell on transfer reliability as well as rate and room configuration to UAE agents, honeymoon and luxury specialists.",
        ["island resort Dubai", "Maldives representation UAE", "resort sales Dubai", "luxury leisure"], "dubai2"),
    "luxury-tourist-train-representation-india-uae": (
        "Luxury Train Representation Dubai",
        "Luxury and international rail representation for India and UAE: distribute scenic train journeys and rail passes through Dubai travel agencies.",
        ["luxury train Dubai", "scenic rail representation", "rail passes UAE", "Europe rail sales"], "dubai2"),
    "luxury-villa-representation-dubai": (
        "Luxury Villa Representation Dubai",
        "Luxury villa representation in Dubai: dependable property access, capacity information and clear ownership of urgent issues for travel trade partners.",
        ["luxury villa Dubai", "villa rental representation", "private villa sales UAE"], "dubai2"),
    "luxury-yacht-charter-representation-dubai": (
        "Yacht Charter Representation Dubai",
        "Yacht charter representation in Dubai: win VIP private charters and corporate waterfront events via concierges, luxury advisors and event planners.",
        ["yacht charter Dubai", "Dubai Marina charters", "luxury yacht representation", "corporate events yacht"], "dubai3"),
    "medical-tourism-marketing-agency-india-uae": (
        "Medical Tourism Representation Dubai",
        "Medical tourism representation between India and the UAE: build trusted patient referral pipelines from GCC clinics to Indian hospitals.",
        ["medical tourism UAE", "India medical tourism", "patient referral GCC", "healthcare marketing Dubai"], "og"),
    "mice-representation-agency-uae": (
        "MICE Representation Agency Dubai",
        "MICE representation in Dubai and the UAE: build qualified venue, planner and corporate buyer relationships with event-ready offers and tracked follow-up.",
        ["MICE representation Dubai", "event venue sales UAE", "meetings incentives conferences", "corporate planners"], "dubai3"),
    "ota-distribution-partner-dubai": (
        "OTA Distribution Partner Dubai",
        "Find an OTA distribution partner in Dubai: bookable availability, consistent content and a guest servicing route for hotels and tour suppliers.",
        ["OTA Dubai", "online travel agency partner UAE", "hotel OTA distribution", "channel distribution"], "dubai2"),
    "pharma-cold-chain-cargo-gsa-dubai": (
        "Pharma Cold Chain Cargo GSA Dubai",
        "Pharma cold chain cargo GSA in Dubai: start from qualified lanes and validated temperature requirements, then sell to pharma forwarders via DXB.",
        ["pharma cargo Dubai", "cold chain airfreight", "temperature controlled cargo", "pharma GSA"], "dubai2"),
    "private-jet-charter-gsa-dubai": (
        "Private Jet Charter GSA Dubai",
        "Private jet charter GSA in Dubai: agree the aircraft profile, home base and quoting boundaries, then reach UAE brokers, family offices and corporates.",
        ["private jet charter Dubai", "private aviation GSA", "charter brokers UAE", "business jet"], "dubai7"),
    "safari-lodge-representation-dubai": (
        "Safari Lodge Representation Dubai",
        "Safari lodge representation in Dubai: pair property detail with reliable access and transfer information for UAE luxury and family travel advisors.",
        ["safari lodge Dubai", "Africa safari representation", "luxury safari UAE", "lodge sales"], "dubai2"),
    "ski-resort-representation-dubai": (
        "Ski Resort Representation Dubai",
        "Ski resort representation in Dubai: workable arrival logistics plus lift, equipment and instruction details that UAE agencies can quote with confidence.",
        ["ski resort Dubai", "winter sports representation", "ski packages UAE", "ski tour operators"], "dubai2"),
    "sports-tourism-hospitality-gsa-dubai": (
        "Sports Tourism Hospitality GSA Dubai",
        "Sports tourism and hospitality GSA in Dubai: an inventory plan covering ticket categories, accommodation and event transport for UAE trade buyers.",
        ["sports hospitality Dubai", "sports tourism GSA", "event tickets packages", "UAE sports travel"], "dubai2"),
    "student-travel-representation-dubai": (
        "Student Travel Representation Dubai",
        "Student travel representation in Dubai: meet school requirements for learning outcomes, supervision and supplier documentation before you pitch UAE schools.",
        ["student travel Dubai", "school tours UAE", "educational travel representation", "group travel"], "dubai2"),
    "theme-park-gsa-representation-dubai": (
        "Theme Park GSA Representation Dubai",
        "Theme park GSA in Dubai: support agencies with dated inventory, clear restrictions and reliable redemption for tickets, passes and group sales.",
        ["theme park GSA Dubai", "attraction tickets UAE", "theme park passes", "group sales"], "dubai2"),
    "tourism-board-marketing": (
        "Tourism Board Representation Dubai",
        "Tourism board representation for the Middle East from Dubai: map suitable operators, media, associations and distribution partners for your destination.",
        ["tourism board representation", "destination marketing Middle East", "tourism office Dubai", "trade campaigns"], "dubai2"),
    "tourism-representation-agency-dubai": (
        "Travel Representation Agency Dubai",
        "Tourism representation agency in Dubai: a scoped destination market-entry mandate with source-market planning and qualified travel trade decision-makers.",
        ["tourism representation agency Dubai", "destination market entry", "source market UAE", "travel representation"], "dubai2"),
    "travel-agency-partnerships-dubai": (
        "Travel Agency Partnerships Dubai",
        "Build travel agency partnerships in Dubai: qualify retail and wholesale segments, train sellers and track enquiries through to booked business.",
        ["travel agency partnerships Dubai", "wholesale agencies UAE", "agent training", "trade partnerships"], "og"),
    "travel-tech-representation-middle-east": (
        "Travel Tech SaaS Representation Dubai",
        "Travel tech and SaaS representation in the Middle East from Dubai: buyer targeting, demos and partner qualification for software, GDS and booking platforms.",
        ["travel tech Dubai", "travel SaaS Middle East", "software GSA", "booking platform sales"], "dubai2"),
    "travel-trade-roadshows-dubai": (
        "B2B Travel Roadshow Management Dubai",
        "Manage B2B travel roadshows in Dubai: focused workshops, partner invitations and follow-up tracking that turn face-to-face meetings into pipeline.",
        ["travel roadshow Dubai", "B2B workshops UAE", "trade roadshow management", "buyer events"], "dubai3"),
    "ultra-luxury-wedding-representation": (
        "Destination Wedding GSA Dubai",
        "Ultra-luxury destination wedding representation from Dubai: reach high-value celebration planners with qualified partner selection and full discretion.",
        ["destination wedding Dubai", "luxury wedding representation", "wedding planners UAE", "celebration travel"], "dubai2"),
    "wellness-retreat-representation-dubai": (
        "Wellness Retreat Representation Dubai",
        "Wellness retreat representation in Dubai: clear inclusions and suitability information so UAE travel advisors can place the right guests in your programme.",
        ["wellness retreat Dubai", "wellness tourism UAE", "spa resort representation", "retreat sales"], "dubai2"),
}

# Reference guides and navigation pages: path (relative to repo) -> entry.
OTHERS = {
    "gsa/uae/dubai/index.html": (
        "Dubai GSA Representation: Airline & Hotel",
        "Dubai GSA representation for airlines, cargo carriers, luxury hotels, DMCs and tourism boards. Scope a UAE sales mandate and build trade pipeline fast.",
        ["GSA representation Dubai", "airline GSA", "cargo GSA", "hotel representation", "DMC representation", "tourism board representation"], "hub"),
    "gsa/uae/index.html": (
        "UAE GSA Representation: Dubai & Abu Dhabi",
        "Compare Dubai trade distribution, Abu Dhabi institutional buyers and Ras Al Khaimah resort programmes, and decide which workflows need separate authority.",
        ["UAE GSA", "Dubai GSA", "Abu Dhabi GSA", "Ras Al Khaimah", "airline cargo hotel representation UAE"], "dubai2"),
    "gsa/index.html": (
        "Global GSA Network: Airline, Hotel & Cargo",
        "Commercial representation for airlines, cargo operators, hotels, DMCs and tourism boards across the UAE, India, Saudi Arabia, Qatar and Oman.",
        ["global GSA network", "airline GSA", "hotel representation", "cargo GSSA", "GCC and India representation"], "og"),
    "gsa/guides/best-gsa-companies-in-dubai/index.html": (
        "How to Compare GSA Companies in Dubai",
        "Compare Dubai GSA companies on a consistent scope: mandate, authority, buyer access, reporting and the evidence to request from every candidate.",
        ["best GSA companies Dubai", "GSA comparison", "GSA selection checklist", "Dubai GSA providers"], "dubai2"),
    "gsa/guides/dubai-airline-gsa-tender-process/index.html": (
        "Dubai Airline GSA Tender Process",
        "Run a Dubai airline GSA tender: set scope and territory, shortlist bidders, score proposals and agree commercial and reporting terms before appointment.",
        ["airline GSA tender Dubai", "GSA RFP", "GSA selection process", "airline appointment"], "dubai2"),
    "gsa/guides/dubai-outbound-travel-market-evidence/index.html": (
        "Dubai Outbound Travel Market Evidence",
        "Evidence behind Dubai's outbound travel market, and how airlines and tourism principals can use it to size demand, pick segments and plan GSA mandates.",
        ["Dubai outbound travel", "UAE outbound market", "travel demand evidence", "market sizing"], "dubai2"),
    "gsa/guides/dubai-vs-abu-dhabi/index.html": (
        "Dubai vs Abu Dhabi Airline GSA Hub",
        "Dubai or Abu Dhabi for your airline GSA? Compare each hub against your routes, account base and on-the-ground responsibilities before you choose.",
        ["Dubai vs Abu Dhabi GSA", "UAE GSA hub", "airline GSA location", "dual hub representation"], "dubai2"),
    "gsa/guides/cargo-gssa-capacity-planning-uae/index.html": (
        "Cargo GSSA Capacity Planning in the UAE",
        "Cargo GSSA capacity planning for the UAE: align uplift, lanes, commodities and cut-offs with forwarder demand at Dubai and Abu Dhabi hubs.",
        ["cargo GSSA capacity planning", "UAE air cargo", "DXB DWC AUH cargo", "forwarder demand"], "dubai2"),
    "gsa/guides/uae-air-freight-market-outlook/index.html": (
        "UAE Air Freight Market Outlook",
        "A practical UAE air freight outlook for carriers and cargo GSSAs: lanes, commodities and capacity signals to review before setting a Dubai sales plan.",
        ["UAE air freight outlook", "air cargo market UAE", "cargo GSSA planning", "Dubai cargo demand"], "dubai2"),
}


def esc(s):
    return html.escape(s, quote=True)


def build_block(url, title, desc, keywords, img, section):
    fname, w, h, alt = IMAGES[img]
    img_url = f"{SITE}/{fname.replace(' ', '%20')}"
    kw = ", ".join(dict.fromkeys(keywords + BASE_KW))
    t = esc(title)
    d = esc(desc)
    lines = [
        f"<title>{t}</title>",
        f'<meta name="description" content="{d}">',
        f'<meta name="keywords" content="{esc(kw)}">',
        '<meta name="author" content="Koonafa Global">',
        '<meta name="geo.region" content="AE-DU">',
        '<meta name="geo.placename" content="Dubai">',
        f'<meta property="og:type" content="website">',
        f'<meta property="og:site_name" content="{BRAND}">',
        '<meta property="og:locale" content="en_GB">',
        f'<meta property="og:title" content="{t}">',
        f'<meta property="og:description" content="{d}">',
        f'<meta property="og:url" content="{url}">',
        f'<meta property="og:image" content="{img_url}">',
        f'<meta property="og:image:width" content="{w}">',
        f'<meta property="og:image:height" content="{h}">',
        f'<meta property="og:image:alt" content="{esc(alt)}">',
        f'<meta property="article:section" content="{esc(section)}">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<meta name="twitter:title" content="{t}">',
        f'<meta name="twitter:description" content="{d}">',
        f'<meta name="twitter:image" content="{img_url}">',
        f'<meta name="twitter:image:alt" content="{esc(alt)}">',
    ]
    return "\n".join(lines)


STRIP = [
    r'<title>.*?</title>\s*',
    r'<meta\s+name="(?:description|keywords|author|geo\.region|geo\.placename)"[^>]*>\s*',
    r'<meta\s+property="(?:og|article):[^"]*"[^>]*>\s*',
    r'<meta\s+name="twitter:[^"]*"[^>]*>\s*',
]


def full_title(base):
    t = f"{base} | {BRAND}"
    return t


def process(path, base, desc, kws, img, section):
    p = ROOT / path
    src = p.read_text(encoding="utf-8")
    head_end = src.index("</head>")
    head, rest = src[:head_end], src[head_end:]
    canon = re.search(r'<link rel="canonical" href="([^"]+)"', head)
    if not canon:
        raise SystemExit(f"no canonical: {path}")
    url = canon.group(1)
    old_title = html.unescape(re.search(r"<title>(.*?)</title>", head, re.S).group(1))
    m = re.search(r'<meta name="description" content="([^"]*)"', head)
    old_desc = html.unescape(m.group(1)) if m else None
    title = full_title(base)
    for pat in STRIP:
        head = re.sub(pat, "", head, flags=re.S)
    block = build_block(url, title, desc, kws, img, section)
    # insert after the viewport meta so title stays near the top of <head>
    vp = re.search(r'<meta name="viewport"[^>]*>\s*', head)
    head = head[: vp.end()] + block + "\n" + head[vp.end():]
    # keep JSON-LD WebPage name/description in sync
    def sync(m):
        node = m.group(0)
        node = re.sub(r'("name": ")[^"]*(")', lambda x: x.group(1) + title.replace('"', '\\"') + x.group(2), node, count=1)
        node = re.sub(r'("description": ")[^"]*(")', lambda x: x.group(1) + desc.replace('"', '\\"') + x.group(2), node, count=1)
        return node
    head = re.sub(r'\{"@type": "WebPage"[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', sync, head, count=1)
    p.write_text(head + rest, encoding="utf-8")
    return title, desc


def main():
    jobs = []
    for slug, (base, desc, kws, img) in SERVICES.items():
        section = "Dubai GSA Services"
        jobs.append((f"gsa/uae/dubai/{slug}/index.html", base, desc, kws, img, section))
    for path, (base, desc, kws, img) in OTHERS.items():
        section = "GSA Guides" if "/guides/" in path else "Dubai GSA" if path.startswith("gsa/uae/dubai") else "GSA Network"
        jobs.append((path, base, desc, kws, img, section))
    bad = 0
    for path, base, desc, kws, img, section in jobs:
        title = full_title(base)
        if not (118 <= len(desc) <= 160) or len(title) > 65:
            print(f"LENGTH {path}: title={len(title)} desc={len(desc)}")
            bad += 1
    if bad and "--force" not in sys.argv:
        sys.exit(1)
    for job in jobs:
        process(*job)
    print(f"updated {len(jobs)} pages")


if __name__ == "__main__":
    main()
