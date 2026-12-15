# /gsa/india/ hub: keyword ownership map

Page: `https://www.koonafa.com/gsa/india/` (built by `scripts/build_gsa_india_hub.py`).
Search volumes are **not** included: validate every term in Google Keyword Planner first.

## Role of this page
The India hub owns the **country-level** terms. Service-specific terms (airline GSA, hotel representation, DMC, cruise and so on) belong to the pages under `/gsa/india/<service>/`; metro terms belong to the four city desks. The hub links down with descriptive anchors and never targets those terms in its title or H1.

| Layer | Terms (to validate) | Intent | Owner | On the hub |
|---|---|---|---|---|
| Primary | GSA India; GSA representation India; general sales agent India | Commercial | `/gsa/india/` | Title, H1, description, FAQ |
| Definitional | what does a GSA do in India; GSA vs branch office | Informational | `/gsa/guides/…` | One-line answer + FAQ |
| Service | airline GSA India; hotel representation India; DMC representation India; tourism board representation India; cruise GSA India | Commercial | `/gsa/india/<service>/` | Service-family cards (anchor = service name) |
| Metro | GSA Mumbai; GSA Delhi NCR; GSA Bengaluru; GSA Hyderabad | Local | `/gsa/india/<city>/` | Metro desk cards |
| Fees / contract | airline GSA commission; hotel representation fees; DMC representation contract | Consideration | `/gsa/guides/…` | Decision-guide chips |

## Cannibalisation rules
1. No service or city name in the hub title or H1.
2. Hub answers stay one or two sentences; depth lives on the service page or guide.
3. New India service pages are added to `FAMILIES` in the build script and to the "browse all" list (generated from the page itself), so every service page keeps a hub link.
4. Anchors name the destination ("Air cargo GSA"), not the hub's own primary phrase.

## Structure
Hero → What an India GSA does (definition) → Four metro desks → Ten service families + full directory → How a mandate works → Decision guides → FAQ (FAQPage schema) → CTA → France trade desk.
Structured data: BreadcrumbList, CollectionPage (metro `ItemList`), Service, FAQPage.
