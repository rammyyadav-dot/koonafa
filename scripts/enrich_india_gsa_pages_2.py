#!/usr/bin/env python3
"""Second batch of the India GSA "commercial scope" enrichment (see
enrich_india_gsa_pages.py for the mechanism). Covers the remaining service
pages under /gsa/india/<slug>/ that have an FAQ block. City desks, the France
page and the redirected passenger-airline page are intentionally excluded.

Idempotent (marker comments). Fails loudly if a related link points at a page
that does not exist.

    python3 scripts/enrich_india_gsa_pages_2.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import enrich_india_gsa_pages as base  # noqa: E402

ROOT = base.ROOT
M = base.METROS
S = lambda t: [x.strip() for x in t.split("|")]
R = lambda *pairs: [(pairs[i], "/gsa/india/%s/" % pairs[i + 1]) for i in range(0, len(pairs), 2)]
RAW = {}


def P(slug, h2, intro, models, channels, inputs, f1, f2, related, coverage=M):
    RAW[slug] = dict(h2=h2, intro=intro, models=S(models), channels=S(channels), coverage=coverage,
                     inputs=S(inputs), faqs=[f1, f2], related=related)


# ---------------------------------------------------------------- airlines & aviation
P("airline-gsa", "How an airline GSA appointment works in India",
  "For carriers entering or growing in India that need a sales and administrative partner on the ground.",
  "Full GSA appointment with sales and station support|Sales-only representation under carrier ticketing|Commission or override structure agreed with the carrier",
  "Travel agents and consolidators|Corporate accounts and TMCs|Cargo and group desks|Airport and ground handling partners",
  "Route plan, fares and distribution rules|Agency commission and incentive scheme|Approval limits and escalation contacts",
  ("What authority does an airline GSA hold in India?", "That is set in the GSA agreement and by the carrier's regulatory position. We confirm the scope with the airline, including sales, ticketing and settlement, before we start."),
  ("Can a carrier with no flights to India yet appoint a GSA?", "Yes. A pre-launch appointment builds agent awareness and corporate pipeline before the first flight, so the route opens with demand."),
  R("Outsourced airline sales management", "airline-sales-management", "Offline carrier representation", "offline-carrier-representation", "B2B airline inventory distribution", "b2b-airline-distribution", "Air cargo GSA", "cargo-airline-gsa"))
P("cargo-airline-gsa", "How an air cargo GSA mandate works in India",
  "Sell belly and freighter capacity to Indian forwarders and shippers through a representative who knows the trade lanes.",
  "Capacity sales on agreed lanes|Forwarder account management with rate reviews|Station and handling coordination support",
  "Freight forwarders and consolidators|Exporters and importers by sector|Pharma, perishables and e-commerce shippers|Customs brokers and handling agents",
  "Lane map, capacity and cut-off times|Rate cards and surcharge rules|Dangerous goods and special cargo acceptance policy",
  ("Which Indian cargo sectors are worth targeting first?", "That depends on your lanes and aircraft. We look at volume and fit by sector, such as pharma, perishables, textiles or e-commerce, before building the account list."),
  ("Do you handle the booking and documentation?", "We manage the commercial relationship and support the booking flow. Airway bills and compliance remain with the carrier and its handling agents."),
  R("Airline GSA in India", "airline-gsa", "Charter flight GSA", "charter-flight-gsa", "Outsourced airline sales management", "airline-sales-management"))
P("charter-flight-gsa", "How a charter flight GSA mandate works in India",
  "Place charter capacity with Indian groups, event organisers and tour operators who plan flights months ahead.",
  "Seat and whole-aircraft sales on agreed seasons|Group desk with quote support|Per-charter commission on confirmed contracts",
  "Tour operators with charter programmes|Pilgrimage and large-group organisers|Event and sports hospitality planners|Corporate and incentive buyers",
  "Aircraft type, seat map and operating base|Charter pricing and payment terms|Operating licences and regulatory approvals",
  ("When should a charter operator start selling in India?", "Early. Group planners confirm space well ahead of departure, so appointing a representative before the season opens gives buyers time to plan."),
  ("Can you help with Indian permits and approvals?", "We coordinate with your operations team and local advisers, but regulatory filings stay the operator's responsibility."),
  R("Private jet charter GSA", "private-jet-charter-gsa", "Business aviation services", "business-aviation-services", "Airline GSA in India", "airline-gsa"))
P("private-jet-charter-gsa", "How a private jet charter GSA mandate works in India",
  "Introduce operators and brokers to Indian buyers who book through trust rather than search.",
  "Operator representation with quote turnaround SLAs|Broker introduction and relationship programme|Retainer plus per-booking success fee",
  "Charter brokers and aviation consultants|Family offices and wealth advisers|Corporate flight departments|Luxury concierge and travel advisors",
  "Fleet, bases and operating authority|Quote process and payment terms|Insurance, safety audit and licence documents",
  ("Why do Indian buyers want a local contact for private jets?", "Time zones, payment methods and trust matter. A local representative shortens response times and helps buyers verify the operator."),
  ("How are private jet enquiries handled once they arrive?", "We qualify the request, pass full details to your ops desk and keep the buyer informed until the quote is accepted or closed."),
  R("Private aviation representation", "private-aviation-representation", "VIP FBO representation", "vip-fbo-representation", "Charter flight GSA", "charter-flight-gsa", "Business aviation services", "business-aviation-services"),
  "Delhi NCR, Mumbai, Bengaluru and Hyderabad, with other cities on request")
P("business-aviation-services", "How business aviation services representation works",
  "Handling, trip support and flight-planning companies reach Indian operators and brokers through a local advocate.",
  "Service-provider representation with operator outreach|Broker and flight-department programme|Event and trade-show presence",
  "Business jet operators and management companies|Charter brokers|Corporate flight departments|FBOs and ground handlers",
  "Services, airports and coverage|Pricing and service-level terms|Regulatory approvals and insurance",
  ("What business aviation services sell well to Indian operators?", "Trip support, permits, handling and fuel coordination matter most for international flights. We lead with what removes friction for the buyer."),
  ("Do you introduce us to FBO and handling partners?", "Yes, where it fits the brief. We map partners and agree who we introduce you to before outreach."),
  R("Private aviation representation", "private-aviation-representation", "VIP FBO representation", "vip-fbo-representation", "Private jet charter GSA", "private-jet-charter-gsa"),
  "Delhi NCR, Mumbai, Bengaluru and Hyderabad")
P("vip-fbo-representation", "How VIP FBO representation works for India",
  "Fixed-base operators and VIP terminals need Indian operators to know their service before the flight is planned.",
  "Terminal representation with operator outreach|Handling-rate and service-package promotion|Event-linked campaigns around travel peaks",
  "Business jet operators and charter brokers|Flight-planning and trip-support firms|Corporate flight departments|Luxury concierge services",
  "Airports, hours and handling capability|Handling rates and fee structure|Security, customs and immigration procedures",
  ("What do Indian operators ask an FBO before choosing it?", "Typically slot availability, handling fees, customs and immigration support, hangar space and turnaround times. We prepare a clear answer pack."),
  ("Can you represent several terminals in one mandate?", "Yes. Each location is scoped so operators can compare them without confusion."),
  R("Business aviation services", "business-aviation-services", "Private jet charter GSA", "private-jet-charter-gsa", "Private aviation representation", "private-aviation-representation"),
  "Delhi NCR, Mumbai, Bengaluru and Hyderabad")
P("offline-carrier-representation", "How offline carrier representation works",
  "An airline with no scheduled flights to India can still build demand and agent relationships before launch.",
  "Pre-launch awareness and agent education|Interline and codeshare relationship building|Transition to full GSA when the route opens",
  "Agents and consolidators|Corporate and MICE buyers|Partner airlines for interline|Travel media and trade bodies",
  "Network, connecting options and fares|Agency terms and booking access|Launch timeline and milestones",
  ("What can an airline sell in India with no direct flight?", "Connecting itineraries via hubs, partner flights and future-route awareness. We position what you can book today and prepare the market for launch."),
  ("How is success measured before the first flight?", "By agent registrations, trained staff, corporate meetings and pipeline built, agreed at kickoff."),
  R("Airline GSA in India", "airline-gsa", "Outsourced airline sales management", "airline-sales-management", "B2B airline inventory distribution", "b2b-airline-distribution"))
P("b2b-airline-distribution", "How B2B airline inventory distribution works in India",
  "Move seats and fares through Indian agents, consolidators and platforms that serve the trade.",
  "Consolidator and sub-agent distribution|Fare-filing and agent-tier programme|Platform and API partner onboarding",
  "Consolidators and wholesalers|Travel agents and sub-agent networks|OTAs and B2B portals|Corporate TMCs",
  "Fare, commission and incentive rules|Booking channels and API access|Settlement and credit terms for trade partners",
  ("How do consolidators differ from direct agents in India?", "Consolidators aggregate smaller agents and often hold negotiated fares and credit. We agree which partners get which products."),
  ("Can you support new fare products or promotions?", "Yes. We brief agents, track uptake and report back so fares can be adjusted."),
  R("Airline GSA in India", "airline-gsa", "OTA inventory distribution", "ota-inventory-distribution", "B2B travel trade partner", "b2b-travel-trade-partner"))

# ---------------------------------------------------------------- hotels & bedbanks
P("hotel-representation", "How hotel representation works in India",
  "A single point of contact for Indian agents, TMCs and corporates who book your property.",
  "Retainer-based hotel representation|Commission-linked sales on agent bookings|Seasonal campaigns tied to outbound peaks",
  "Travel agents and wholesalers|Corporate travel desks and TMCs|Wedding and MICE planners|OTAs and B2B portals",
  "Rates, packages and trade terms|Photos, floorplans and factsheets|Blackout dates and cancellation rules",
  ("How is hotel representation different from a booking engine?", "A booking engine takes reservations. Representation builds the relationships and training that make Indian buyers send you bookings."),
  ("Do you work for city hotels or only resorts?", "Both. City hotels lean on corporate and MICE demand, resorts on leisure and weddings, and we plan accordingly."),
  R("Hotel GSA network", "hotel-gsa-network", "Luxury hotel GSA", "luxury-hotel-gsa", "Boutique hotel representation", "boutique-hotel-representation", "Outbound hotel marketing", "outbound-hotel-marketing"))
P("hotel-gsa-network", "How the pan-India hotel GSA network works",
  "One mandate that reaches every major Indian travel market instead of separate appointments by city.",
  "Network retainer covering several metros|Metro-by-metro rollout in phases|Shared reporting across all desks",
  "Agents and wholesalers in each metro|Corporate and MICE buyers|OTAs and B2B platforms|Regional tour operators",
  "Priority metros and segments|Rate structure by market|Contact for sales and reservations",
  ("Why a network rather than one desk?", "Indian buyers cluster in several metros with different strengths. A network covers them under one brief and one report."),
  ("Can we start in one city and expand?", "Yes. Many hotels start in Delhi NCR or Mumbai and add markets as results come in."),
  R("Hotel representation in India", "hotel-representation", "Luxury hotel GSA", "luxury-hotel-gsa", "Hotel wholesale distribution", "hotel-wholesale-distribution"))
P("luxury-hotel-gsa", "How a luxury hotel GSA mandate works in India",
  "High-net-worth Indian travellers book through advisors and concierges who need to know the property personally.",
  "Luxury advisor programme with personal introductions|Private-client event and showcase calendar|Retainer plus performance on advisor-sourced stays",
  "Luxury travel advisors and designers|Private banks, family offices and concierges|Honeymoon and wedding specialists|Corporate gifting and executive travel desks",
  "Signature experiences and room categories|Advisor rates and VIP amenity rules|Photography and brand guidelines",
  ("How do you reach high-net-worth Indian travellers?", "Mostly through the advisors and concierges they trust, plus selective private events. We focus on introductions over broad advertising."),
  ("Do Indian luxury guests have special requirements?", "Often: vegetarian and Jain dining, multi-generational rooms and festival-season stays. We brief your team before the first booking."),
  R("Boutique hotel representation", "boutique-hotel-representation", "Luxury resort sales office", "resort-sales-office", "Hotel representation in India", "hotel-representation", "Luxury safari lodges", "luxury-safari-lodges"))
P("boutique-hotel-representation", "How boutique hotel representation works in India",
  "Independent hotels win through story and fit. This mandate tells that story to the advisors who place guests.",
  "Boutique collection representation|Story-led advisor and planner outreach|Retainer with per-booking incentives",
  "Boutique and experiential travel advisors|Honeymoon and anniversary specialists|Design-led travel agencies|Content and influencer partners",
  "Property story, design and signature experiences|Advisor rates and booking route|Capacity and minimum-stay rules",
  ("Can small independent hotels afford representation?", "Yes, if the scope fits. We scale activity to a smaller property and focus on a few high-value advisor relationships."),
  ("How do you tell a boutique hotel's story to agents?", "With a short specification pack, strong imagery and one-to-one briefings, so advisors can describe the stay in their own words."),
  R("Luxury hotel GSA", "luxury-hotel-gsa", "Hotel representation in India", "hotel-representation", "Hotel sales agent for foreign resorts", "hospitality-sales-agent"))
P("hospitality-sales-agent", "How a hospitality sales agent for foreign resorts works",
  "An outsourced sales presence for resorts that have no Indian office.",
  "Sales agent on retainer reporting to the resort|Commission on confirmed bookings|Launch plan with 90-day targets",
  "Leisure travel agents and wholesalers|Wedding and honeymoon planners|Corporate and incentive buyers|Family and group tour operators",
  "Rates, packages and Indian-market offers|Sales and reservations contacts|Marketing assets and approvals",
  ("What does a resort sales agent do day to day?", "Calls and visits agents, runs trainings, handles enquiries and feeds back market intelligence to your team."),
  ("Is this a full-time dedicated person?", "That depends on the brief. We agree the time and team up front so you know what is dedicated and what is shared."),
  R("Luxury resort sales office", "resort-sales-office", "Hotel representation in India", "hotel-representation", "Outbound hotel marketing", "outbound-hotel-marketing"))
P("resort-sales-office", "How a resort sales office in India works",
  "A virtual sales office that acts as your Indian team for trade, corporate and wedding business.",
  "Virtual sales office with named contacts|Dedicated resort desk within a shared team|Hybrid with periodic trade roadshows",
  "Agents, wholesalers and OTAs|Wedding and MICE planners|Luxury advisors|Corporate buyers",
  "Resort factsheet and rate structure|Allocation and release policy|Sales director contact for escalations",
  ("What does a resort sales office replace?", "It gives you an Indian phone number, email and team without the cost of a local entity, while you keep contract and pricing control."),
  ("Can the office handle group and wedding enquiries?", "Yes. We qualify enquiries and pass complete briefs to your sales team for quoting."),
  R("Luxury hotel GSA", "luxury-hotel-gsa", "Hospitality sales agent", "hospitality-sales-agent", "Destination wedding GSA", "destination-wedding-gsa"))
P("outbound-hotel-marketing", "How outbound hotel marketing works in India",
  "Create demand for your hotel among Indian travellers and the agents who advise them.",
  "Trade and consumer campaign blend|Agent incentive and training programme|Retainer with campaign reporting",
  "Travel agents and wholesalers|OTAs and online partners|Travel media and creators|Corporate and wedding planners",
  "Campaign goals and budget|Offers, rates and booking links|Brand guidelines and approval flow",
  ("How do you measure a hotel marketing campaign in India?", "By agent engagement, enquiries and attributed bookings, reported against targets set before launch."),
  ("Do you run consumer advertising too?", "Where it fits. Most hotels start with trade, which is cheaper and builds repeat business, and add consumer activity later."),
  R("Hotel representation in India", "hotel-representation", "Outbound tourism PR agency", "tourism-trade-pr", "Destination marketing agency", "destination-marketing-agency"))
P("hotel-wholesale-distribution", "How hotel wholesale distribution works in India",
  "Place net rates with wholesalers and bedbanks that supply thousands of Indian agents.",
  "Wholesaler contracting and rate management|Allotment and release programme|Quarterly production reviews",
  "Wholesalers and consolidators|Bedbanks and hotel aggregators|OTAs with B2B supply|Corporate and MICE platforms",
  "Net rate structure and parity rules|Allotment, cut-off and cancellation terms|Channel connectivity or API details",
  ("How do you avoid rate-parity problems with wholesale?", "We agree net rates and channel rules with you before contracting, so wholesale does not undercut your direct pricing."),
  ("Which Indian wholesalers should a hotel contract first?", "Those with strong agent reach in your target segments. We shortlist by production history and service quality."),
  R("Bedbank representation", "bedbank-representation", "Wholesale hotel aggregator representation", "wholesale-hotel-aggregator", "Hotel API distribution", "hotel-api-distribution", "B2B hotel inventory partner", "b2b-hotel-inventory-partner"))
P("wholesale-hotel-aggregator", "How wholesale hotel aggregator representation works",
  "Aggregators sit between suppliers and thousands of agents. This mandate puts your inventory in their hands.",
  "Supplier-side representation to aggregators|Content and rate-quality programme|Contracted production targets",
  "Hotel aggregators and consolidators|B2B portals and OTAs|Large agency groups|Corporate booking platforms",
  "Content, images and rate plans|Connectivity method and mapping|Commercial terms and payment rules",
  ("What does an aggregator need from a hotel supplier?", "Clean content, accurate rates and fast confirmations. Poor mapping loses bookings, so we check data quality before launch."),
  ("Can we limit which aggregators receive our rates?", "Yes. We agree an approved list and review it as production shows what works."),
  R("Hotel wholesale distribution", "hotel-wholesale-distribution", "Bedbank representation", "bedbank-representation", "Hotel API distribution", "hotel-api-distribution"))
P("b2b-hotel-inventory-partner", "How B2B hotel inventory partnerships work in India",
  "Give Indian travel agents a reliable way to book your hotels, on terms that suit both sides.",
  "Agent network onboarding and training|Tiered net-rate programme|Service desk for agent queries",
  "Independent travel agents|Agent networks and sub-agent platforms|Wholesalers and DMCs|Corporate and group desks",
  "Net rates and agent commission model|Booking route and confirmation times|Cancellation and amendment rules",
  ("How do small agents book B2B hotels?", "Usually through a portal, wholesaler or assisted desk. We make sure there is a simple route with clear support."),
  ("What credit terms do Indian agents expect?", "Practices vary. We agree prepayment or credit rules with you so risk is clear before onboarding."),
  R("Hotel wholesale distribution", "hotel-wholesale-distribution", "Hotel API distribution", "hotel-api-distribution", "B2B travel trade partner", "b2b-travel-trade-partner"))
P("hotel-api-distribution", "How hotel API distribution works in India",
  "Connect your inventory to the Indian platforms that book by API.",
  "Connectivity partner shortlist and onboarding|Content and rate-plan mapping support|Production tracking by channel",
  "OTAs and B2B booking platforms|Wholesalers with API access|Corporate booking tools|Bedbanks and aggregators",
  "API documentation and credentials process|Rate plans, availability and content feed|Technical contact for integration",
  ("Do you build the API integration?", "We coordinate commercial and technical contacts and test with each partner. Integration work stays with your connectivity provider."),
  ("How long does an API partner take to go live?", "Mapping and testing set the pace. We plan a staged go-live and track bookings before adding more partners."),
  R("OTA inventory distribution", "ota-inventory-distribution", "Wholesale hotel aggregator", "wholesale-hotel-aggregator", "Travel technology representation", "travel-technology-representation"))
P("bedbank-representation", "How bedbank representation works in India",
  "Bring your bedbank's inventory to Indian agents and platforms that need reliable net rates.",
  "Representation retainer with account targets|Key-account management for top agents|Agent training and support",
  "Wholesalers and OTAs|Large agency groups|Corporate and MICE platforms|Tour operators with outbound programmes",
  "Inventory coverage and destinations|Net rate and markup policy|Integration options and support",
  ("What do Indian buyers value in a bedbank?", "Competitive net rates, wide Indian-city destination coverage, fast support and flexible payment. We position against those points."),
  ("Do you also represent bedbanks to hotels?", "No. This mandate is about selling bedbank supply to Indian buyers."),
  R("Bedbank account management", "bedbank-account-management", "Outsourced bedbank sales team", "bedbank-sales-team", "Hotel wholesale distribution", "hotel-wholesale-distribution"))
P("bedbank-account-management", "How bedbank account management works in India",
  "Keep and grow the Indian accounts that already book with you.",
  "Named account manager for priority accounts|Quarterly business reviews with production data|Retention and upsell plans",
  "Top-producing agents and OTAs|Corporate booking platforms|Wholesale partners|Dormant accounts with reactivation potential",
  "Account list and booking history|Rate and incentive policy|Support escalation path",
  ("What does account management add after the first sale?", "Regular reviews, issue handling and growth plans, so key buyers keep booking with you."),
  ("Can you reactivate accounts that have gone quiet?", "Yes. We review why they stopped and propose a targeted offer or service fix."),
  R("Bedbank representation", "bedbank-representation", "Outsourced bedbank sales team", "bedbank-sales-team", "Hotel API distribution", "hotel-api-distribution"))
P("bedbank-sales-team", "How an outsourced bedbank sales team works in India",
  "A dedicated Indian sales team for your bedbank without setting up a local entity.",
  "Dedicated or shared sales team|Targets by new accounts and production|Weekly pipeline reporting",
  "Agencies and OTAs|Wholesalers and consolidators|Corporate and MICE buyers|Online platforms",
  "Sales targets and territories|Pricing authority and discount limits|Training and product material",
  ("Who manages the outsourced team?", "We run daily activity and report to your commercial lead. You set targets and pricing limits."),
  ("How quickly can the team start selling?", "After a short onboarding on your product and tools. We agree a first-90-day plan at kickoff."),
  R("Bedbank representation", "bedbank-representation", "Bedbank account management", "bedbank-account-management", "Wholesale hotel aggregator", "wholesale-hotel-aggregator"))

# ---------------------------------------------------------------- cruise
P("cruise-gsa", "How a cruise GSA mandate works in India",
  "Cruise lines enter India through agents, consolidators and corporate buyers who need education before they sell.",
  "Exclusive India representation with sales targets|Trade education and certification programme|Seasonal campaigns for Asia and Europe sailings",
  "Cruise-trained travel agents|Consolidators and wholesalers|MICE and incentive planners|Luxury and family travel advisors",
  "Itineraries, fares and commission rules|Agent booking access and payment terms|Marketing assets and approval flow",
  ("Do Indian travellers book cruises through agents?", "Mostly yes. Education and clear information on dining, documents and ports are what move agents to sell cruise."),
  ("Can a cruise GSA also promote charters and groups?", "Yes. Groups, weddings and corporate charters are scoped as separate lines within the mandate."),
  R("Cruise sales office", "cruise-sales-office", "Cruise marketing agency", "cruise-marketing-agency", "Outbound cruise trade distribution", "cruise-consolidator", "Cruise MICE and charters", "cruise-mice-charters"))
P("cruise-sales-office", "How a cruise sales office in India works",
  "Get a local cruise sales presence without an Indian entity.",
  "Virtual sales office with named contacts|Agent hotline and enquiry handling|Quarterly roadshow calendar",
  "Travel agents and wholesalers|Corporate and group planners|Family and multigenerational travel specialists|OTAs selling cruise",
  "Sailing schedule and fares|Group and commission rules|Sales contact for escalations",
  ("What is the benefit of an India sales office?", "Agents get answers in their time zone and language, which speeds quoting and booking."),
  ("Does the office issue bookings?", "It handles enquiries and supports booking through your channels. Contracts and payment remain with the cruise line."),
  R("Cruise GSA India", "cruise-gsa", "Cruise marketing agency", "cruise-marketing-agency", "Luxury cruise distribution", "luxury-cruise-distribution"))
P("cruise-marketing-agency", "How a cruise marketing agency mandate works in India",
  "Create awareness and demand for cruising among Indian travellers and the agents who sell it.",
  "Trade and consumer marketing mix|Agent incentive and training campaigns|Retainer with campaign reporting",
  "Travel agents and wholesalers|Consumer segments: families, honeymooners, retirees|Travel media and creators|Corporate and MICE planners",
  "Marketing goals and budget|Brand guidelines and offers|Booking links and agent tools",
  ("What stops Indian travellers from booking cruises?", "Common worries are food, documents and value. Campaigns that answer these directly convert better."),
  ("Do you plan campaigns around Indian holidays?", "Yes. Summer breaks, Diwali and wedding seasons shape timing and offers."),
  R("Cruise GSA India", "cruise-gsa", "Cruise sales office", "cruise-sales-office", "Outbound tourism PR agency", "tourism-trade-pr"))
P("cruise-consolidator", "How outbound cruise trade distribution works in India",
  "Supply cruise inventory to the consolidators and agents who reach Indian buyers.",
  "Consolidator contracting and allocation|Agent onboarding and tiering|Production reviews by sailing season",
  "Consolidators and wholesalers|Travel agents and OTAs|Group and charter specialists|Corporate buyers",
  "Allocations, net rates and release terms|Payment and credit policy|Training schedule for agents",
  ("What does a cruise consolidator do for suppliers?", "It aggregates demand from many agents, which gives cruise lines wider Indian reach without contracting each agent."),
  ("How are consolidators chosen?", "By agent reach, cruise experience, financial standing and service quality, agreed with you before any contract."),
  R("Cruise GSA India", "cruise-gsa", "Luxury cruise distribution", "luxury-cruise-distribution", "River cruise GSA", "river-cruise-gsa"))
P("cruise-mice-charters", "How cruise MICE, wedding and charter sales work from India",
  "Whole-ship and group sailings are sold through planners with long lead times.",
  "Group and charter desk with proposal support|Wedding and event specialist outreach|Per-contract commission on charters",
  "Corporate incentive planners|Wedding planners|Large family and community group organisers|Event and sports hospitality buyers",
  "Group rates, deposits and release schedule|Onboard event spaces and rules|Charter availability and conditions",
  ("How early do Indian groups book a cruise charter?", "Often a year or more ahead, so early appointment and clear terms help win planners."),
  ("Can weddings be held onboard?", "Policies differ by line and ship. We confirm what is permitted and present it clearly to planners."),
  R("Cruise GSA India", "cruise-gsa", "Expedition cruise", "expedition-cruise", "Corporate incentive travel", "corporate-incentive-travel"))
P("luxury-cruise-distribution", "How luxury cruise distribution works in India",
  "High-net-worth Indian travellers book luxury sailings through advisors who value personal service.",
  "Luxury advisor programme|Private-client event series|Retainer plus per-booking incentives",
  "Luxury travel advisors|Private bankers and wealth managers|Honeymoon and anniversary specialists|Family office travel desks",
  "Ship and suite details|Advisor commission and benefits|Onboard credit and booking offers",
  ("How is luxury cruise different to sell in India?", "Buyers want personal guidance, privacy and tailored shore experiences, so introductions matter more than discounts."),
  ("Can you host advisor events or ship visits?", "Yes, where the line supports it. We plan guest lists and follow-up with you."),
  R("Cruise GSA India", "cruise-gsa", "Expedition cruise", "expedition-cruise", "River cruise GSA", "river-cruise-gsa", "Luxury yacht charter", "yacht-charter-representation"))
P("river-cruise-gsa", "How a river cruise GSA mandate works in India",
  "River cruising suits Indian travellers who want Europe in comfort. This mandate educates the agents who can sell it.",
  "Agent education and fam programme|Group and family departures|Seasonal campaigns for river seasons",
  "Europe specialist agents|Senior and multigenerational group organisers|Honeymoon and anniversary advisors|Tour operators packaging river cruise",
  "Departures, fares and inclusions|Vegetarian and special dining policy|Pre- and post-cruise package options",
  ("Why do river cruises appeal to Indian travellers?", "Slow pace, no repacking and included meals suit families and older travellers, especially on Europe trips."),
  ("What food options matter to Indian guests?", "Vegetarian and Jain meals are common requests. We confirm what the line can provide so agents can promise it."),
  R("Cruise GSA India", "cruise-gsa", "Luxury cruise distribution", "luxury-cruise-distribution", "Europe DMC in India", "europe-dmc-representation"))
P("expedition-cruise", "How expedition cruise representation works in India",
  "Polar, Galapagos and remote-region voyages are sold to experienced, high-value Indian travellers.",
  "Specialist advisor programme|Expedition briefings and virtual events|Retainer plus per-booking incentive",
  "Luxury and adventure travel advisors|Wildlife and photography tour operators|High-net-worth private clients|Corporate gifting and milestone-trip buyers",
  "Itineraries, ship specifications and fitness requirements|Fares, deposits and cancellation terms|Visa and insurance guidance",
  ("Who books expedition cruises in India?", "A small, high-spending group: experienced travellers, wildlife enthusiasts and milestone-celebration buyers. We target these through advisors."),
  ("Do agents need special training to sell expeditions?", "Yes. Itineraries, weather and safety rules are specific, so we prepare a short product briefing and Q&A."),
  R("Luxury cruise distribution", "luxury-cruise-distribution", "Cruise GSA India", "cruise-gsa", "Adventure tourism representation", "adventure-tourism-representation", "Wildlife and ecotourism", "wildlife-ecotourism"))
P("yacht-charter-representation", "How luxury yacht charter representation works in India",
  "Private yacht charters are sold through brokers and advisors who place high-value clients.",
  "Broker and advisor introduction programme|Fleet showcase with quote support|Per-charter commission on confirmed bookings",
  "Luxury travel advisors|Family offices and concierges|Corporate event and incentive buyers|Wedding and celebration planners",
  "Fleet, locations and crew details|Charter rates, APA and payment terms|Licences, insurance and safety documentation",
  ("How do Indian clients choose a yacht charter?", "By destination, crew reputation and privacy. Brokers expect verified information and quick, accurate quotes."),
  ("Can you represent a single yacht or a fleet?", "Both. Fleets are scoped by region and vessel type so buyers can compare options easily."),
  R("Luxury cruise distribution", "luxury-cruise-distribution", "Private jet charter GSA", "private-jet-charter-gsa", "Luxury hotel GSA", "luxury-hotel-gsa"))

# ---------------------------------------------------------------- DMC
P("dmc-representation", "How DMC representation works in India",
  "Destination management companies need Indian agents to know and trust their ground product.",
  "Retainer with sales targets by agent segment|Familiarisation and training programme|Commission-linked quote support",
  "Outbound travel agents and tour operators|Wedding and MICE planners|Corporate travel desks|OTAs and B2B platforms",
  "Destinations, services and sample itineraries|Net-rate and quote process|Licences and insurance documents",
  ("What makes a DMC attractive to Indian agents?", "Fast, accurate quotes, vegetarian-friendly services, Hindi-speaking support and clear itineraries."),
  ("Can one mandate cover several destinations?", "Yes. We scope by destination so each has its own pipeline and reporting."),
  R("Overseas DMC sales agent", "overseas-dmc-sales-agent", "DMC trade marketing", "dmc-trade-marketing", "DMC MICE sales", "dmc-mice-sales", "Destination FAM trips", "destination-fam-trips"))
P("overseas-dmc-sales-agent", "How an overseas DMC sales agent works in India",
  "An Indian sales representative for a DMC that sells ground services abroad.",
  "Named sales agent on retainer|Commission on confirmed files|Pipeline and quote tracking",
  "Outbound tour operators|Travel agents and wholesalers|Wedding, MICE and incentive buyers|Corporate travel desks",
  "Destination coverage and service list|Quote turnaround and commercial terms|Product sheets and sample programmes",
  ("What does the agent do beyond meeting buyers?", "Qualifies enquiries, passes briefs to your quoting team, follows up and reports pipeline."),
  ("How is the agent paid?", "Models include retainer, commission or a mix. We agree the structure and reporting at the start."),
  R("DMC representation in India", "dmc-representation", "DMC MICE sales", "dmc-mice-sales", "Outsourced hospitality sales", "hospitality-sales-agent"))
P("dmc-trade-marketing", "How DMC trade marketing works in India",
  "Make Indian agents choose your DMC when they plan a trip to your destination.",
  "Trade campaign calendar with webinars and roadshows|Agent incentive and quiz programmes|Retainer with campaign reporting",
  "Agents and tour operators|Wedding and MICE planners|Online travel platforms|Travel media",
  "Destination highlights and DMC differentiators|Campaign budget and timeline|Approved offers and assets",
  ("What is the difference between DMC representation and trade marketing?", "Representation builds ongoing relationships. Trade marketing runs defined campaigns to lift awareness and preference."),
  ("How do you measure DMC trade marketing results?", "By agent reach, training attendance, enquiries and quotes, reported against targets."),
  R("DMC representation in India", "dmc-representation", "Destination FAM trips", "destination-fam-trips", "Destination marketing agency", "destination-marketing-agency"))
P("dmc-mice-sales", "How DMC MICE sales support works in India",
  "Bring MICE business to your DMC from Indian corporates and planners.",
  "MICE sales desk with RFP support|Planner introduction and site-visit programme|Per-file commission on confirmed events",
  "Corporate event and travel desks|MICE and incentive agencies|Association and conference organisers|Event management companies",
  "Venue and supplier network|MICE rates and capacity|Case studies and references",
  ("How do you find Indian MICE buyers?", "Through corporate travel and event teams, MICE agencies and associations, targeted by industry and group size."),
  ("Do you help with RFP responses?", "We coordinate the response with your team. Pricing and final sign-off stay with you."),
  R("MICE representation India", "mice-representation", "Corporate MICE and group travel", "mice-corporate-travel", "MICE roadshows and trade events", "mice-roadshows", "DMC representation", "dmc-representation"))
P("europe-dmc-representation", "How Europe DMC representation works in India",
  "Europe is a top outbound market for Indians. This mandate puts your DMC in front of agents who sell it.",
  "Country or multi-country DMC representation|Agent training and Europe fam trips|Seasonal campaigns for summer and Diwali",
  "Europe specialist agents|Honeymoon, family and group operators|Wedding and MICE planners|Corporate incentive buyers",
  "Countries, services and itineraries|Vegetarian and Indian-friendly service details|Quote process and commercial terms",
  ("Which Europe services do Indian agents book most?", "Multi-country tours, honeymoon packages, Switzerland and Paris-focused trips, and groups. We lead with what fits your DMC."),
  ("Can you support Schengen visa-related questions?", "We provide general trade guidance, but visa decisions rest with the consulates and applicants."),
  R("Middle East DMC in India", "middle-east-dmc-representation", "Southeast Asia DMC representation", "southeast-asia-dmc-representation", "DMC representation", "dmc-representation", "Rail and mobility passes", "rail-mobility-representation"))
P("middle-east-dmc-representation", "How Middle East DMC representation works in India",
  "Dubai and the wider Gulf are short-haul favourites for Indian leisure and MICE buyers.",
  "Dubai and GCC DMC representation|Agent training and roadshows|Peak-season campaigns for school breaks and festivals",
  "Leisure agents and tour operators|Corporate incentive and MICE buyers|Wedding and celebration planners|OTAs and B2B platforms",
  "Emirates and services covered|Quote turnaround and commercial terms|Licence and insurance documents",
  ("Why is the Middle East easy to sell from India?", "Short flights, familiar culture and varied product make it a repeat destination for families and corporates."),
  ("Do you also cover Saudi Arabia, Oman and Qatar?", "We scope by country. Each market has different demand and visa rules, so we plan them separately."),
  R("Europe DMC in India", "europe-dmc-representation", "Southeast Asia DMC representation", "southeast-asia-dmc-representation", "DMC MICE sales", "dmc-mice-sales") + [("UAE GSA hub", "/gsa/uae/")])
P("southeast-asia-dmc-representation", "How Southeast Asia DMC representation works in India",
  "Thailand, Singapore, Bali and Vietnam are among the most booked short-haul trips from India.",
  "Country-level DMC representation|Agent education and fam programme|Peak-season campaigns",
  "Leisure agents and online platforms|Honeymoon and family tour operators|Wedding and MICE planners|Corporate incentive buyers",
  "Destinations, services and sample itineraries|Net rates and quote process|Visa and insurance guidance for agents",
  ("Which Southeast Asian destinations do Indian agents sell most?", "Thailand, Singapore, Bali and Vietnam lead, with demand split between families, honeymooners and groups."),
  ("How do you stand out in a crowded market?", "By training agents on your specific strengths, giving fast quotes and offering clear Indian-friendly service details."),
  R("Europe DMC in India", "europe-dmc-representation", "Middle East DMC in India", "middle-east-dmc-representation", "DMC representation", "dmc-representation"))

# ---------------------------------------------------------------- attractions, parks, adventure
P("attraction-ticket-distributor", "How international attraction ticket distribution works",
  "Make attraction tickets easy to buy for Indian agents, OTAs and wholesalers.",
  "Distribution through wholesalers and OTAs|Direct agent trade programme|Allotment or API-based supply",
  "OTAs and online sellers|Tour operators and agents|DMCs building itineraries|Corporate and group buyers",
  "Ticket types, trade rates and validity|Booking and redemption method|Terms for refunds and date changes",
  ("What is the best way to distribute tickets to Indian agents?", "Usually through a mix of wholesalers, OTAs and API partners. We recommend the mix that fits your inventory and technology."),
  ("How are redemption problems avoided?", "By agreeing a clear voucher or e-ticket process up front and briefing agents on how to use it."),
  R("B2B ticket wholesaler", "b2b-ticket-wholesaler", "Attraction trade marketing", "attraction-trade-marketing", "Theme park passes", "theme-park-passes", "Museum and cultural attractions", "museum-culture-attractions"))
P("attraction-trade-marketing", "How outbound theme park marketing works in India",
  "Create demand gate by gate: agents, campaigns and offers that lift ticket sales from India.",
  "Trade campaign calendar|Agent incentive and quiz programmes|Retainer with reporting",
  "Travel agents and tour operators|OTAs and ticketing platforms|Family and school group planners|Travel media and creators",
  "Park highlights and Indian-market offers|Ticket terms and trade rates|Campaign budget and approvals",
  ("How do you time campaigns for Indian families?", "Around school holidays, festivals and long weekends, when family trips are planned."),
  ("Do you run consumer promotions?", "Where it fits. Most mandates start with trade and add consumer activity once supply and redemption are working."),
  R("Theme park GSA", "theme-park-gsa", "Attraction ticket distribution", "attraction-ticket-distributor", "Amusement park representation", "amusement-park-representation"))
P("b2b-ticket-wholesaler", "How a B2B ticket wholesaler mandate works in India",
  "Wholesalers move large volumes of attraction tickets through agent networks.",
  "Wholesaler contracting and rate agreement|Allocation and release schedule|Production review by quarter",
  "Wholesalers and consolidators|OTAs with B2B supply|Agent networks and portals|DMCs and tour operators",
  "Net rates and wholesale terms|Allocations and cut-offs|Booking and redemption systems",
  ("How do wholesalers price attraction tickets?", "They add a margin on net rates and distribute to agents. We agree price controls so retail prices stay consistent."),
  ("Do you recommend exclusive wholesalers?", "Only when the volume justifies it. Non-exclusive arrangements usually give wider reach."),
  R("Attraction ticket distribution", "attraction-ticket-distributor", "Theme park passes", "theme-park-passes", "B2B travel trade partner", "b2b-travel-trade-partner"))
P("theme-park-passes", "How theme park pass distribution works in India",
  "Park passes sell best when agents understand what is included and how to redeem.",
  "Trade pass programme with clear rate tiers|Agent training and product guides|Seasonal promotion calendar",
  "Travel agents and wholesalers|OTAs and online sellers|Tour operators packaging parks|Corporate and school groups",
  "Pass types, validity and blackout dates|Trade rates and redemption process|Refund and exchange policy",
  ("How do multi-day passes compare with single-day tickets for Indian buyers?", "Families often prefer flexible multi-day options on longer trips. We help agents explain the value clearly."),
  ("Can passes be bundled with flights and hotels?", "Yes. We work with tour operators who package them, within your pricing rules."),
  R("Theme park GSA", "theme-park-gsa", "Theme park group sales", "theme-park-group-sales", "Attraction ticket distribution", "attraction-ticket-distributor"))
P("theme-park-group-sales", "How theme park group sales work from India",
  "Groups bring volume. This mandate targets schools, corporates, families and organisers who book together.",
  "Group sales desk with quote support|School and corporate outreach|Per-group commission on confirmed bookings",
  "School and college tour organisers|Corporate outing and incentive planners|Community and family group leaders|Tour operators with group programmes",
  "Group sizes, rates and deposits|Meal, transport and add-on options|Booking lead times and cancellation rules",
  ("What group size qualifies for special rates?", "That is set by your policy. We make the thresholds and deposits clear to organisers."),
  ("Can you handle school trip requirements?", "Yes. We cover safety, supervision ratios and documentation, which Indian schools ask for."),
  R("Theme park GSA", "theme-park-gsa", "Theme park passes", "theme-park-passes", "Waterpark and adventure park representation", "waterpark-representation"))
P("amusement-park-representation", "How amusement park representation works in India",
  "Parks reach Indian buyers through agents who package them for families and groups.",
  "Park representation with trade targets|Agent education and fam visits|Seasonal promotions",
  "Travel agents and tour operators|OTAs and ticketing platforms|Family and school group planners|Event and corporate outing buyers",
  "Attractions, ticket types and restrictions|Trade rates and redemption|Facilities for Indian guests, such as dining",
  ("What do Indian travellers expect from a park visit?", "Value, food choice, queue management and easy booking. We brief agents on how your park delivers each."),
  ("Do you represent parks in several countries?", "Yes. Each park is scoped separately so reporting stays clear."),
  R("Theme park GSA", "theme-park-gsa", "Waterpark and adventure park representation", "waterpark-representation", "Attraction trade marketing", "attraction-trade-marketing"))
P("waterpark-representation", "How waterpark and adventure park representation works in India",
  "Water and adventure parks are family favourites. This mandate gets them onto Indian agents' itineraries.",
  "Trade rate and ticket programme|Seasonal campaigns for summer travel|Group and school sales support",
  "Travel agents and tour operators|OTAs and platforms|Family and school groups|Corporate outing planners",
  "Rides, age and height rules|Trade rates and redemption|Dress code and safety information for Indian guests",
  ("When do Indian families book waterparks?", "Mostly in summer holidays and long weekends. We time campaigns accordingly."),
  ("Can waterparks be sold with city or beach packages?", "Yes. We work with operators who add them to wider itineraries."),
  R("Theme park GSA", "theme-park-gsa", "Amusement park representation", "amusement-park-representation", "Water sports and marine experiences", "water-sports-representation"))
P("water-sports-representation", "How water sports and marine experience representation works",
  "Diving, snorkelling and marine tours are booked through agents who know the destination.",
  "Operator representation with trade rates|Agent and creator familiarisation|Seasonal promotion calendar",
  "Travel agents and tour operators|OTAs and activity platforms|Beach and island holiday specialists|Corporate and group planners",
  "Activities, safety standards and certifications|Trade rates and booking process|Seasonality and weather policy",
  ("How do agents assess the safety of marine operators?", "They look for certifications, equipment standards and insurance. We prepare a clear safety pack."),
  ("Can you support dive-specific audiences?", "Yes. Dive travel has its own networks and buyers, which we scope as a separate stream."),
  R("Adventure tourism representation", "adventure-tourism-representation", "Waterpark representation", "waterpark-representation", "Yacht charter representation", "yacht-charter-representation"))
P("adventure-tourism-representation", "How adventure tourism representation works in India",
  "Indian demand for active travel is growing. This mandate reaches the agents and communities that serve it.",
  "Operator representation and trade outreach|Creator and community partnerships|Seasonal campaigns",
  "Adventure and activity-focused agents|Tour operators and OTAs|Corporate team-building and incentive buyers|Travel creators and communities",
  "Activities, difficulty levels and age limits|Safety, licensing and insurance|Rates, group sizes and seasonality",
  ("What do Indian adventure travellers ask before booking?", "Safety, fitness requirements, food and group support. Clear answers help agents sell with confidence."),
  ("Do you promote to corporate team-building buyers?", "Yes, as a separate stream with different approval processes."),
  R("Water sports representation", "water-sports-representation", "Wildlife and ecotourism", "wildlife-ecotourism", "Expedition cruise", "expedition-cruise"))
P("wildlife-ecotourism", "How wildlife and ecotourism representation works in India",
  "Conscious travellers want credible, responsible experiences. This mandate connects them with the right operators.",
  "Operator and lodge representation|Responsible-travel positioning and storytelling|Agent and creator education",
  "Safari and wildlife specialist agents|Conscious and luxury travel advisors|Photography and nature tour operators|Corporate sustainability and incentive buyers",
  "Conservation credentials and community impact|Rates, seasons and group sizes|Photography and guiding rules",
  ("How do Indian travellers evaluate ecotourism claims?", "By certifications, community benefit and operator transparency. We help you present these clearly."),
  ("Can you promote both Africa and Asia experiences?", "Yes. Each region is scoped separately because buyers and seasons differ."),
  R("Luxury safari lodge representation", "luxury-safari-lodges", "Safari operator GSA", "safari-operator-gsa", "Adventure tourism representation", "adventure-tourism-representation"))
P("luxury-safari-lodges", "How luxury safari lodge representation works in India",
  "Indian high-net-worth travellers book African safaris through advisors who can describe the experience.",
  "Lodge portfolio representation|Advisor education and fam trips|Retainer plus per-booking incentives",
  "Luxury travel advisors|Honeymoon and family specialists|Photography tour operators|Private clients via concierge services",
  "Lodges, seasons and wildlife highlights|Advisor rates and booking route|Dietary and child policies",
  ("What do Indian guests need at a safari lodge?", "Vegetarian and Jain food options, family rooms and clear child policies. We confirm these before promotion."),
  ("Which months should a lodge focus on?", "Indian demand peaks during school holidays and the winter period, so we plan activity around those windows."),
  R("Safari operator GSA", "safari-operator-gsa", "Wildlife and ecotourism", "wildlife-ecotourism", "Luxury hotel GSA", "luxury-hotel-gsa"))
P("safari-operator-gsa", "How a safari operator GSA mandate works in India",
  "Safari operators reach Indian agents and families through representation that explains itineraries and seasons.",
  "Operator representation with agent targets|Itinerary and quote support|Seasonal campaigns and fam trips",
  "Safari and Africa specialist agents|Family, honeymoon and group operators|Wildlife and photography tour operators|OTAs and platforms",
  "Itineraries, parks and seasons|Net rates and quote process|Licences, insurance and vehicle standards",
  ("How early do Indian travellers book a safari?", "Often six to twelve months ahead for peak periods, so early outreach matters."),
  ("Can you handle combined itineraries, such as Kenya with Dubai?", "Yes. We coordinate with partner DMCs when the itinerary spans several destinations."),
  R("Luxury safari lodge representation", "luxury-safari-lodges", "Wildlife and ecotourism", "wildlife-ecotourism", "DMC representation", "dmc-representation"))
P("sports-tourism-representation", "How sports tourism representation works in India",
  "Indian fans travel for cricket, football, motorsport and golf. This mandate turns that into bookings.",
  "Event-led representation with campaign windows|Package building with travel partners|Retainer plus event-linked fees",
  "Sports tour operators|Corporate hospitality and incentive buyers|Fan clubs and communities|Travel agents with event desks",
  "Event dates, tickets and rights|Package components and prices|Cancellation and transfer rules",
  ("Which sports do Indian fans travel for?", "Cricket leads, followed by football, tennis, Formula 1 and golf. We focus on what fits your event."),
  ("How early should packages be sold?", "As early as tickets are confirmed. Travel and stay packaging needs lead time."),
  R("Sports hospitality GSA", "sports-hospitality-gsa", "Corporate incentive travel", "corporate-incentive-travel", "Shows and entertainment ticketing", "shows-entertainment-ticketing"))
P("shows-entertainment-ticketing", "How shows and live entertainment ticketing distribution works",
  "Theatre, concerts and live shows reach Indian travellers who book them as part of a trip.",
  "Trade ticketing programme with allotments|Agent and OTA integration|Seasonal campaigns",
  "OTAs and experience platforms|Tour operators and agents|DMCs and concierges|Corporate and group buyers",
  "Show schedules and ticket categories|Trade rates and commission|Redemption, refund and exchange policy",
  ("How do Indian travellers discover live shows abroad?", "Mostly through itineraries from agents and booking platforms, so trade distribution is the key."),
  ("Can tickets be sold with hotels and flights?", "Yes, through partners who package them. We agree pricing and redemption rules first."),
  R("Attraction ticket distribution", "attraction-ticket-distributor", "Sports tourism representation", "sports-tourism-representation", "Museum and cultural attractions", "museum-culture-attractions"))

# ---------------------------------------------------------------- MICE & corporate
P("mice-representation", "How MICE representation works in India",
  "Venues and destinations win Indian MICE business through planners and corporate buyers.",
  "Venue or destination retainer|Planner site-inspection programme|Bid and RFP support",
  "MICE and event agencies|Corporate event and travel desks|Association and conference organisers|Incentive planners",
  "Capacity, spaces and facilities|Group rates and lead times|Bid and proposal process",
  ("What do Indian MICE planners look for in an overseas venue?", "Capacity, flights, visa ease, vegetarian catering and a cost they can justify to management."),
  ("Do you support association and conference bids?", "Yes. We help prepare materials and coordinate the proposal, with final bid decisions staying with you."),
  R("MICE roadshows and trade events", "mice-roadshows", "Corporate MICE and group travel", "mice-corporate-travel", "Conference venue promotion", "conference-venue-promotion", "Convention bureau representation", "convention-bureau-representation"))
P("mice-corporate-travel", "How corporate MICE and group travel representation works",
  "Corporate groups travel for meetings, incentives and offsites. This mandate wins those files for your destination or supplier.",
  "Corporate account programme|Group and offsite proposal support|Success-linked fees on confirmed files",
  "Corporate event teams and HR|Incentive and MICE agencies|TMCs with group desks|Event management companies",
  "Group capacity and facilities|Group rates and payment terms|Reference clients and case studies",
  ("How is corporate group business won in India?", "Through relationships with event and HR teams and agencies, backed by a fast, clear proposal."),
  ("What approval steps do corporates need?", "Typically budget, procurement and vendor checks. We prepare documents early to avoid delays."),
  R("MICE representation", "mice-representation", "Corporate incentive travel", "corporate-incentive-travel", "Conference venue promotion", "conference-venue-promotion"))
P("mice-roadshows", "How MICE roadshows and trade events work in India",
  "Meet planners in person across Indian metros and build pipeline from the room.",
  "Multi-city roadshow with curated planner lists|Trade-show presence and meeting scheduling|Post-event pipeline follow-up",
  "MICE and event agencies|Corporate event teams|Incentive planners|Association organisers",
  "Delegation size and supplier line-up|Event budget and calendar|Materials, offers and follow-up resources",
  ("How do you choose which planners to invite?", "By event volume, budget fit and destination interest, agreed with you in advance."),
  ("What happens after the roadshow?", "We follow up every meeting, log leads and report quotes and bids until the pipeline converts or closes."),
  R("MICE representation", "mice-representation", "Convention bureau representation", "convention-bureau-representation", "Destination FAM trips", "destination-fam-trips"))
P("conference-venue-promotion", "How overseas conference venue promotion works",
  "Indian corporates and associations host conferences abroad. This mandate positions your venue in their shortlist.",
  "Venue representation with planner outreach|Site-inspection programme|Bid and proposal support",
  "Conference and event agencies|Corporate event teams|Pharma, IT and BFSI event planners|Association secretariats",
  "Capacity, rooms and technical specifications|Rates, lead times and catering|Accessibility and visa information",
  ("Which Indian industries hold overseas conferences most?", "Pharma, IT, BFSI and direct selling are active. We target by your venue's strengths."),
  ("Do you support hybrid or incentive-linked events?", "Yes, within the venue's capability. We clarify what is possible before pitching."),
  R("MICE representation", "mice-representation", "Luxury event venues", "luxury-event-venues", "Convention bureau representation", "convention-bureau-representation"))
P("convention-bureau-representation", "How convention bureau representation works in India",
  "Bureaus compete for Indian association and corporate events. This mandate puts your city on planners' radar.",
  "Bureau retainer with bid pipeline KPIs|Planner and association outreach|Delegate-boosting and site-visit support",
  "Association and conference organisers|MICE agencies|Corporate event teams|Professional bodies and chambers",
  "City assets, venues and incentives|Bid process and support offered|Case studies of past events",
  ("What does a convention bureau offer Indian planners?", "Venue shortlists, bid support, local introductions and sometimes funding. We present these clearly."),
  ("How long is an association bid cycle?", "Often one to three years ahead of the event, so we plan long-term relationships."),
  R("MICE representation", "mice-representation", "MICE roadshows", "mice-roadshows", "Tourism board representation", "tourism-board-representation"))
P("corporate-incentive-travel", "How corporate incentive travel representation works",
  "Indian companies reward teams with trips. This mandate puts your destination or supplier in front of the planners.",
  "Destination or supplier representation|Planner programme with site visits|Proposal and bid support",
  "Incentive and MICE agencies|Corporate HR and rewards teams|Direct selling and BFSI incentive buyers|Event management companies",
  "Group capacity and activities|Rates, deposits and lead times|Visa and flight access guidance",
  ("Which sectors run the biggest incentive trips?", "Direct selling, BFSI, pharma and auto are common. We target by your capacity and style."),
  ("How much lead time do incentives need?", "Often six to twelve months, so early planner contact matters."),
  R("Incentive destination marketing", "incentive-destination-marketing", "MICE representation", "mice-representation", "Sports hospitality GSA", "sports-hospitality-gsa"))
P("corporate-travel-gsa", "How a corporate travel GSA mandate works in India",
  "Suppliers and TMCs appoint a GSA to win Indian corporate accounts and manage them locally.",
  "Corporate GSA retainer with account KPIs|Account management for named clients|Success-linked fees on contracts",
  "Corporate procurement and travel managers|Indian offices of multinationals|TMCs and consultants|Executive assistants and travel desks",
  "Target sectors and account sizes|Service model and technology|Pricing and reporting terms",
  ("What does a corporate travel GSA do differently from a TMC?", "A GSA represents you in the market and wins accounts. A TMC manages travel for clients."),
  ("Can you support global account roll-outs?", "Yes, for accounts with Indian travel. We coordinate with your global account team."),
  R("Enterprise travel sales", "enterprise-travel-sales", "TMC representation in India", "tmc-representation", "Corporate travel solutions", "corporate-travel-solutions", "Business travel Mumbai and Delhi", "business-travel-gsa-mumbai-delhi"))
P("corporate-travel-solutions", "How scaling corporate travel solutions in India works",
  "Foreign TMCs need servicing, partners and a local identity to win Indian business at scale.",
  "Partner-led expansion with local servicing|Sales and account desk|Fulfilment partnerships",
  "Corporate procurement and travel managers|Domestic TMCs for fulfilment|Technology and expense partners|Indian arms of multinationals",
  "Service model and SLAs|Technology and reporting tools|Pricing and payment terms",
  ("How can a foreign TMC serve Indian clients without an entity?", "Often through a local fulfilment partner and a representative who manages the relationship. We help structure this."),
  ("What do Indian corporates expect from a TMC?", "Responsive support, local payment options, GST-compliant invoicing and clear reporting."),
  R("Corporate travel fulfilment", "corporate-travel-fulfilment", "TMC representation", "tmc-representation", "Corporate travel GSA", "corporate-travel-gsa"))
P("corporate-travel-fulfilment", "How a B2B corporate travel fulfilment partner works in India",
  "Deliver global travel programmes in India through a partner that books, services and reports locally.",
  "Fulfilment partnership with SLAs|Programme onboarding for global clients|Quarterly service reviews",
  "Global TMCs and travel programmes|Corporate travel managers|Indian offices of multinationals|Technology and expense platforms",
  "Programme scope and volumes|Service levels and technology interfaces|Invoicing and reconciliation rules",
  ("What does fulfilment cover?", "Booking, ticketing, changes and support for travellers in India, under your programme rules."),
  ("How do you maintain quality against global standards?", "Through agreed SLAs, regular reviews and shared reporting."),
  R("Corporate travel solutions", "corporate-travel-solutions", "B2B TMC network", "b2b-tmc-network", "Duty of care partner", "duty-of-care-travel"))
P("duty-of-care-travel", "How corporate travel compliance and duty of care partners work in India",
  "Indian corporates need traveller tracking, risk support and policy compliance, especially for international staff.",
  "Representation of risk and compliance providers|Pilot programmes with named corporates|Retainer plus performance fees",
  "Corporate travel and HR heads|Security and risk managers|TMCs and fulfilment partners|Insurers and assistance firms",
  "Services, coverage and support hours|Pricing and integration with TMC tools|Compliance and data-handling practices",
  ("Who buys duty of care services in India?", "Travel, HR and security leads, often in multinationals and IT or pharma firms with staff abroad."),
  ("Do you cover data protection concerns?", "We help present your approach. Detailed legal advice should come from qualified counsel."),
  R("Corporate travel GSA", "corporate-travel-gsa", "Corporate travel fulfilment", "corporate-travel-fulfilment", "Travel technology representation", "travel-technology-representation"))
P("tmc-representation", "How TMC representation works in India",
  "Global TMCs enter India through representation that finds clients and local partners.",
  "TMC representation retainer|Partner and client matching|Success-linked fees",
  "Corporate procurement and travel managers|Indian multinationals|Domestic TMCs for partnerships|Consultants and procurement advisors",
  "Service model and countries covered|Technology stack and reporting|Fee and pricing structure",
  ("Do Indian corporates use foreign TMCs?", "Yes, mainly multinationals following global programmes. Local servicing partners help win domestic firms too."),
  ("How long does it take to win a first client?", "Procurement cycles are long, so we plan a multi-stage pipeline with measurable steps."),
  R("B2B TMC network", "b2b-tmc-network", "Corporate travel GSA", "corporate-travel-gsa", "Enterprise travel sales", "enterprise-travel-sales"))

# ---------------------------------------------------------------- destinations, tourism, tech, ground, luxury
P("destination-marketing-agency", "How destination marketing in India works",
  "Create demand for your destination among Indian agents and travellers.",
  "Trade and consumer campaign mix|Agent training and fam programmes|Retainer with campaign reporting",
  "Travel agents and tour operators|OTAs and platforms|Travel media and creators|Wedding and MICE planners",
  "Destination story and priority segments|Budget and calendar|Approved assets and offers",
  ("How do you plan destination marketing for India?", "We research which segments fit, set campaign goals, and combine trade education with selective consumer activity."),
  ("Can small destinations compete with big ones?", "Yes, with a clear niche and strong agent education."),
  R("Tourism board representation", "tourism-board-representation", "Destination FAM trips", "destination-fam-trips", "Outbound tourism PR agency", "tourism-trade-pr", "Incentive destination marketing", "incentive-destination-marketing"))
P("destination-fam-trips", "How destination trade education and fam trips work",
  "Familiarisation trips turn agents into advocates. This mandate selects, plans and follows up.",
  "Fam trip design and delegate selection|Virtual training and webinar series|Post-trip follow-up and tracking",
  "High-producing agents|Tour operators and wholesalers|Wedding and MICE planners|Travel media and creators",
  "Destination highlights and itinerary|Suppliers and budget for the trip|Follow-up offers",
  ("How many agents should join a fam trip?", "Smaller groups work better. We select agents by sales potential and mix the groups for networking."),
  ("How is the return on a fam trip measured?", "By bookings, quotes and agent engagement in the months after the trip."),
  R("Destination marketing agency", "destination-marketing-agency", "DMC trade marketing", "dmc-trade-marketing", "Tourism board representation", "tourism-board-representation"))
P("tourism-board-representation", "How tourism board representation works in India",
  "National and regional boards appoint a representative to run India marketing and trade outreach.",
  "Board representation with annual plan|Trade and consumer campaigns|Roadshows and fam trips",
  "Travel agents and tour operators|MICE and wedding planners|Travel media and creators|Airlines and partners",
  "Marketing objectives and budget|Approved destination messaging|Local contacts and reporting expectations",
  ("What does a tourism board representative do?", "Runs your Indian marketing, trade engagement and events, and reports market intelligence."),
  ("Can one representative promote several regions?", "Yes, when they share a brief. Each region has its own targets and reporting."),
  R("Destination marketing agency", "destination-marketing-agency", "Outbound tourism PR agency", "tourism-trade-pr", "Convention bureau representation", "convention-bureau-representation", "Destination FAM trips", "destination-fam-trips"))
P("tourism-trade-pr", "How outbound tourism PR works in India",
  "Earn coverage and trade trust through stories journalists and agents want to share.",
  "Retainer PR with media and trade coverage|Press trips and launch events|Creator and influencer partnerships",
  "Travel and lifestyle media|Trade publications|Travel creators|Industry events and associations",
  "Stories, news and spokespeople|Calendar of launches and events|Approvals and crisis contacts",
  ("How do you measure PR results?", "By coverage quality, reach and trade engagement, with clear links to enquiries where possible."),
  ("Do you handle crisis communication?", "We support communications guidance, but legal decisions stay with your organisation."),
  R("Destination marketing agency", "destination-marketing-agency", "Tourism board representation", "tourism-board-representation", "Outbound hotel marketing", "outbound-hotel-marketing"))
P("travel-technology-representation", "How travel technology representation works in India",
  "Indian agents and TMCs adopt tools when the value is clear. This mandate makes it clear.",
  "Representation retainer with adoption KPIs|Pilot programmes with named customers|Partner and integration support",
  "TMCs and agency groups|OTAs and platforms|Corporate travel managers|Hotel and airline distribution teams",
  "Product capabilities and integrations|Pricing and licensing model|Support, onboarding and data-hosting details",
  ("What do Indian travel firms ask about new technology?", "Integration, price, support in local hours and data location. We prepare answers first."),
  ("Do you run pilots?", "Yes. A small pilot with a defined success measure often earns the wider rollout."),
  R("Hotel API distribution", "hotel-api-distribution", "Global B2B travel portal expansion", "global-b2b-travel-portal", "OTA inventory distribution", "ota-inventory-distribution"))
P("global-b2b-travel-portal", "How global B2B travel portal expansion in India works",
  "Portals grow in India by onboarding agents and giving them reasons to book regularly.",
  "Agent acquisition and activation programme|Local partnerships and content|Support desk in Indian hours",
  "Independent agents and networks|Wholesalers and consolidators|Corporate booking teams|Agent associations",
  "Product scope and pricing|Payments and credit terms for India|Support and training resources",
  ("What drives agent adoption of a portal?", "Competitive pricing, simple UX, reliable support and local payment options."),
  ("Can you localise the portal for India?", "We advise on content, payment and support. Technical localisation stays with your team."),
  R("B2B travel trade partner", "b2b-travel-trade-partner", "Travel technology representation", "travel-technology-representation", "OTA inventory distribution", "ota-inventory-distribution"))
P("ota-inventory-distribution", "How OTA inventory distribution works in India",
  "Place inventory with Indian online travel agencies that reach millions of travellers.",
  "OTA contracting and content onboarding|Placement and promotion packages|Quarterly production reviews",
  "Large and mid-size OTAs|Niche and regional platforms|Metasearch partners|Corporate booking tools",
  "Inventory and rate-parity rules|Content, images and descriptions|Connectivity and settlement terms",
  ("How do OTAs choose which inventory to feature?", "By price, content quality, conversion and commercial terms. We help you improve each."),
  ("Can we limit which OTAs sell our product?", "Yes. We agree an approved list and review it regularly."),
  R("Hotel API distribution", "hotel-api-distribution", "B2B airline inventory distribution", "b2b-airline-distribution", "Global B2B travel portal", "global-b2b-travel-portal"))
P("b2b-travel-trade-partner", "How a B2B travel trade partner works in India",
  "Reach agents nationwide through one partner that handles training, support and reporting.",
  "Trade partnership with national reach|Agent tiering and incentives|Quarterly reviews",
  "Agents across tier-1 and tier-2 cities|Wholesalers and consolidators|OTAs and B2B portals|Agent associations",
  "Product and trade rates|Booking channels and support|Incentive budget",
  ("How wide is nationwide reach in India?", "It depends on the partners. We map coverage by city and segment so expectations are clear."),
  ("Can you train agents in regional languages?", "Where needed, yes. Regional language support increases adoption outside the metros."),
  R("B2B TMC network", "b2b-tmc-network", "Hotel GSA network", "hotel-gsa-network", "Global B2B travel portal", "global-b2b-travel-portal"))
P("dynamic-packaging-supply", "How dynamic packaging and ancillary supply distribution works",
  "Add tours, transfers and activities to the packages Indian agents and OTAs build.",
  "Ancillary supply distribution|API or content-feed onboarding|Production tracking by product",
  "OTAs and dynamic packaging platforms|Wholesalers and tour operators|Corporate and group planners|DMCs",
  "Product list, rates and availability feeds|Booking and confirmation process|Terms for amendments and cancellations",
  ("What ancillaries sell best in packages?", "Transfers, attractions, tours and insurance. We prioritise by margin and ease of integration."),
  ("Do I need an API?", "Not always. Content feeds or assisted booking work for smaller suppliers."),
  R("Airport transfer distribution", "airport-transfer-distribution", "Ground transportation B2B", "ground-transportation-b2b", "OTA inventory distribution", "ota-inventory-distribution"))
P("airport-transfer-distribution", "How airport transfer supply distribution works in India",
  "A booked transfer for every arrival: bring transfer supply to Indian agents and platforms.",
  "Transfer supply onboarding|Agent and OTA integration|Service-level reporting",
  "OTAs and B2B platforms|Travel agents and tour operators|DMCs and corporate TMCs|Hotel and resort partners",
  "Coverage, vehicles and pricing|Meet-and-greet and waiting-time rules|Booking system and confirmation method",
  ("What do Indian travellers expect from transfers?", "Reliable pickup, clear communication and fair pricing. Agents need quick confirmations."),
  ("Do you cover private and shared transfers?", "Yes. We scope each so agents can quote the right option."),
  R("Ground transportation B2B", "ground-transportation-b2b", "Chauffeur and premium transfer GSA", "chauffeur-service-gsa", "Dynamic packaging supply", "dynamic-packaging-supply"))
P("ground-transportation-b2b", "How ground transportation B2B partnerships work in India",
  "Transfers, coaches and chauffeurs sold to Indian trade partners.",
  "Supplier representation with trade terms|Agent and DMC onboarding|Service-level tracking",
  "Travel agents and tour operators|DMCs and MICE planners|Corporate TMCs|OTAs and B2B platforms",
  "Fleet, coverage and pricing|Booking and cancellation rules|Insurance and licence documents",
  ("Which ground services do Indian agents book most?", "Airport transfers, city tours, coach groups and chauffeur days. We prioritise by your fleet."),
  ("Can you represent coach operators for large groups?", "Yes. Group buyers need capacity guarantees, so we agree these first."),
  R("Airport transfer distribution", "airport-transfer-distribution", "Vehicle rental network", "vehicle-rental-network", "Chauffeur and premium transfer GSA", "chauffeur-service-gsa"))
P("chauffeur-service-gsa", "How chauffeur and premium transfer GSA works in India",
  "Premium chauffeur services reach Indian executives and luxury travellers through concierges and agents.",
  "Provider representation with premium trade terms|Concierge and advisor programme|Per-booking commission",
  "Luxury travel advisors|Corporate travel desks and EAs|Concierges and wealth managers|Event and wedding planners",
  "Fleet, cities and chauffeur standards|Rates and booking process|Insurance and licensing",
  ("Why do Indian travellers book chauffeurs abroad?", "For comfort and trust: familiar service, clear pricing and Hindi-speaking drivers where available."),
  ("Can you cover multiple cities?", "Yes, as long as service standards stay consistent."),
  R("Ground transportation B2B", "ground-transportation-b2b", "Luxury mobility representation", "luxury-mobility-representation", "Airport transfer distribution", "airport-transfer-distribution"))
P("car-rental-gsa", "How a car rental GSA mandate works in India",
  "Indian travellers rent cars abroad when agents make it easy. This mandate sets that up.",
  "Rental brand representation with agent targets|Agent training and booking access|Seasonal promotions",
  "Travel agents and OTAs|Self-drive holiday operators|Corporate travel desks|Tour operators",
  "Locations, vehicle classes and rates|Driver licence and deposit rules|Insurance and booking process",
  ("What do Indian renters need to know abroad?", "Licence validity, deposits, insurance and driving rules. Clear guidance reduces refusals at the counter."),
  ("Can you promote self-drive and chauffeur options together?", "Yes. We position each to the buyer group it suits."),
  R("Vehicle rental network", "vehicle-rental-network", "Ground transportation B2B", "ground-transportation-b2b", "Chauffeur and premium transfer GSA", "chauffeur-service-gsa"))
P("vehicle-rental-network", "How an international vehicle rental network is built in India",
  "Connect rental suppliers with Indian agents and platforms that sell them in travel packages.",
  "Network of rental partners under one brief|Agent and platform onboarding|Production reporting by market",
  "Travel agents and OTAs|DMCs and tour operators|Corporate TMCs|Self-drive specialists",
  "Locations and fleet details|Rates and commission terms|Booking and cancellation rules",
  ("What does a rental network offer Indian agents?", "One point of contact for many countries, simpler quotes and consistent support."),
  ("Do you add insurance and extras?", "We help present them clearly, within each supplier's rules."),
  R("Car rental GSA", "car-rental-gsa", "Ground transportation B2B", "ground-transportation-b2b", "B2B travel trade partner", "b2b-travel-trade-partner"))
P("luxury-mobility-representation", "How luxury mobility and supercar experience representation works",
  "Supercars, luxury drives and premium experiences sold to high-net-worth Indian travellers.",
  "Experience representation with advisor programme|Private-client and event partnerships|Per-booking commission",
  "Luxury travel advisors|Concierges and wealth managers|Corporate gifting buyers|Event and wedding planners",
  "Fleet, locations and experience formats|Pricing and deposit rules|Insurance, licence and age requirements",
  ("Who books supercar experiences in India?", "Affluent individuals, groups and corporate hosts. Concierges and advisors are the usual route."),
  ("What documents do drivers need?", "Valid licences, ID and often a deposit. We make requirements clear before booking."),
  R("Chauffeur and premium transfer GSA", "chauffeur-service-gsa", "Luxury hotel GSA", "luxury-hotel-gsa", "Private jet charter GSA", "private-jet-charter-gsa"))

P("destination-wedding-gsa", "How a destination wedding GSA mandate works in India",
  "Indian destination weddings are large, planned early and decided by families. This mandate puts your venue in the conversation.",
  "Venue and destination representation|Planner showcase and site-visit programme|Per-wedding sales support on live enquiries",
  "Destination wedding planners|Wedding designers and houses|Travel agents with wedding desks|DMCs and venue partners",
  "Guest capacity, buyout and catering rules|Seasonality, licences and legal requirements|Planner commission and hold terms",
  ("How far ahead do Indian families book destination weddings?", "Usually twelve months or more, with site visits before commitment. We plan outreach to match."),
  ("Can you help with vegetarian, Jain and multi-day catering needs?", "We brief planners on what your venue can deliver, since catering is often a deciding factor."),
  R("Wedding planner network", "wedding-planner-network", "Luxury event venues", "luxury-event-venues", "Hotel representation in India", "hotel-representation"))


def check_links():
    bad = []
    for slug, d in RAW.items():
        for label, href in d["related"]:
            if not (ROOT / href.strip("/") / "index.html").exists():
                bad.append((slug, href))
    return bad


def main():
    bad = check_links()
    if bad:
        sys.exit("missing related targets: %r" % bad)
    base.PAGES.clear()
    base.PAGES.update(RAW)
    base.main()


if __name__ == "__main__":
    main()
