# /gsa/europe/ hub: keyword ownership map

Page: `https://www.koonafa.com/gsa/europe/` (built by `scripts/build_gsa_europe_hub.py`).
Search volumes are **not** included: validate every term in Google Keyword Planner first.

## Role of this page
The Europe hub owns the **continent-level** terms for representing European suppliers (DMCs, hotels, attractions, tourism boards) to trade buyers. Country terms belong to the country hubs, and the multi-country "Europe DMC in India" term stays with `/gsa/india/europe-dmc-representation/`. The hub links down with descriptive anchors and keeps "France", "UK", "Switzerland" and "DMC in India" out of its title and H1.

| Layer | Terms (to validate) | Intent | Owner | On the hub |
|---|---|---|---|---|
| Primary | Europe GSA; Europe representation company; Europe tourism representation | Commercial | `/gsa/europe/` | Title, H1, description, FAQ |
| Multi-country DMC | Europe DMC in India; Europe DMC representation | Commercial | `/gsa/india/europe-dmc-representation/` | Mandate card, guide chip, CTA |
| Country | France DMC in India; UK DMC in India; Switzerland DMC in India; Italy / Spain / Nordics / Croatia DMC | Commercial | country hubs (see below) | Country cards (anchor = country name) |
| Service | Paris DMC; London DMC; hotel representation UK; hotel representation DACH; tourism roadshows | Commercial | existing child pages | Key links per country card and the full directory |
| Mandate | hotel representation India; tourism board representation India; attraction ticket distribution | Commercial | `/gsa/india/<mandate>/` | "Europe mandates by product" cards |
| Informational | Indian outbound insights for French/UK suppliers; Schengen help; direct DMC vs bedbank | Informational | France and UK guide pages | Guide chips |

## Country hub owners
France `/gsa/india/france/`, UK `/global/representation/dmc-destinations/uk/`, Switzerland `…/switzerland/`, Italy `…/italy/`, Spain `…/spain/`, Scandinavia `…/scandinavia/`, Croatia `…/croatia/`.

## Cannibalisation rules
1. No country or "in India" wording in the hub title or H1; the hub speaks about Europe as a whole.
2. The duplicate `/global/representation/core-dmc-representation/europe-dmc-representation-in-india/` is not linked from the hub; `/gsa/india/europe-dmc-representation/` is the single Europe DMC target.
3. Hub answers stay one or two sentences; depth lives on the country hub or service page.
4. The directory is a curated list in the builder. Labels come from each page's own `<title>`, and the build fails if any linked page is missing.

## Structure
Hero → What a Europe GSA does → Which country desk fits (6 cards) → Europe mandates by product + full directory → How a mandate works → Guides → FAQ (FAQPage schema) → CTA.
Structured data: BreadcrumbList, CollectionPage (country `ItemList`), Service (provider linked to the Organization node), Organization, FAQPage.
No hreflang: this is a topic hub, not a locale variant.
