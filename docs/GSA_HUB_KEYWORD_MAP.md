# /gsa/ hub: keyword ownership map

Page: `https://www.koonafa.com/gsa/` (built by `scripts/build_gsa_hub.py`).
Search volumes are **not** included: validate every term in Google Keyword Planner before committing budget or copy changes.

## Role of this page
The hub owns the **global, mandate-level and definitional** terms. Every market, city and service term belongs to a child page, so the hub links down with descriptive anchors and never targets those terms in its title or H1.

## Keyword ownership

| Layer | Terms (to validate) | Intent | Owner | On the hub |
|---|---|---|---|---|
| Primary | global GSA network; general sales agent services; GSA representation | Commercial / navigational | `/gsa/` | Title, H1, meta description, FAQ |
| Definitional | what is a GSA; GSA vs GSSA; GSA vs branch office | Informational | `/gsa/guides/…` | One-line answer + FAQ, then link to guide |
| Mandate | airline GSA; cargo GSSA; hotel representation; DMC representation; tourism board representation | Commercial | Dubai / India service pages | Mandate cards with links only |
| Market | GSA Dubai; GSA India; GSA Saudi Arabia; GSA Qatar; GSA Oman | Commercial / local | `/gsa/uae/`, `/gsa/india/`, `/gsa/saudi-arabia/`, `/gsa/qatar/`, `/gsa/oman/` | Market cards (anchor = country name) |
| City | GSA Mumbai; GSA Riyadh; GSA Doha … | Local | City desk pages | City links under each market card |
| Comparison / fees | airline GSA commission; hotel representation fees; Dubai vs Abu Dhabi GSA | Consideration | `/gsa/guides/…` | Decision-guide chips |

## Cannibalisation rules
1. Do not put a country or city name in the hub title or H1. Those belong to the market pages.
2. Do not write a hub section that answers a guide's question in full. Give the short answer and link.
3. One page per intent: new Dubai/India service terms go on the matching service page, never on the hub.
4. Internal anchors name the destination ("Airline GSA in Dubai"), not the generic head term, so the hub's primary phrases are not repeated as anchors for child pages.

## Page structure (visual → topic)
Hero (global, primary term) → What a GSA does (definition, snippet target) → Four mandates → Choose your market → How a mandate works → Decision guides → FAQ (FAQPage schema) → CTA.

## Structured data
BreadcrumbList, CollectionPage with a markets `ItemList`, Service, FAQPage.
