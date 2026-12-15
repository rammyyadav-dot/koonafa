# /gsa/uae/ hub: keyword ownership map

Page: `https://www.koonafa.com/gsa/uae/` (built by `scripts/build_gsa_uae_hub.py`).
Search volumes are **not** included: validate every term in Google Keyword Planner first.

## Role of this page
The UAE hub owns the **country-level** terms and the Dubai / Abu Dhabi / Ras Al Khaimah comparison. Emirate terms belong to the three emirate hubs; service terms to the pages beneath them. The hub links down with descriptive anchors and keeps "Dubai GSA", "Abu Dhabi GSA" and "Ras Al Khaimah GSA" out of its title and H1.

| Layer | Terms (to validate) | Intent | Owner | On the hub |
|---|---|---|---|---|
| Primary | UAE GSA; GSA representation UAE; general sales agent UAE | Commercial | `/gsa/uae/` | Title, H1, description, FAQ |
| Comparison | Dubai vs Abu Dhabi GSA; which emirate for GSA | Consideration | `/gsa/guides/dubai-vs-abu-dhabi/` | Emirate cards + chip link |
| UAE-wide mandate | dual-hub GSA UAE; cargo GSSA UAE; aviation and tourism GSA UAE; agency onboarding UAE | Commercial | `/gsa/uae/<mandate>/` | "UAE-wide mandates" cards |
| Emirate | GSA Dubai; GSA Abu Dhabi; GSA Ras Al Khaimah | Local | `/gsa/uae/<emirate>/` | Emirate cards (anchor = emirate name) |
| Service | airline GSA Dubai; hotel representation Abu Dhabi; DMC representation Ras Al Khaimah … | Commercial | `/gsa/uae/<emirate>/<service>/` | Six key links per emirate + full directory |
| Definitional | GSA vs GSSA; IATA CASS settlement | Informational | `/gsa/guides/…` | FAQ answer + guide chips |

## Cannibalisation rules
1. No emirate or service name in the hub title or H1.
2. Hub answers stay one or two sentences; depth lives on the emirate hub, service page or guide.
3. The "browse all" directory is generated from the child pages' titles, so new UAE pages appear automatically after a rebuild and never lose a hub link.
4. Dubai-specific commercial terms are owned by `/gsa/uae/dubai/` (see `scripts/enrich_dubai_gsa_meta.py`); this hub must not repeat its title.

## Structure
Hero → What a UAE GSA does → Which emirate fits (3 cards) → UAE-wide mandates + full directory → How a mandate works → Decision guides → FAQ (FAQPage schema) → CTA to the proposal page.
Structured data: BreadcrumbList, CollectionPage (emirate `ItemList`), Service, FAQPage.
