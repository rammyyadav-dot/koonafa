# Redirect audit (Search Console "Page with redirect", 113 URLs, 11/12/2026)

## Findings
| Area | Result |
|---|---|
| `_redirects` (1,707 rules) | No chains, loops, duplicate sources or malformed lines; every destination resolves to a file that exists |
| XML sitemaps (2,995 URLs) | No URL is a redirect source; every sitemap file is listed in `sitemap-index.xml` |
| Canonicals (all live pages) | Every page has exactly one canonical, equal to its own URL |
| Internal links | **1,214 links in 653 files pointed at redirect sources** (`/GSA` ×387, `/global/UAE/dubai/` ×266, `/gsa/europe-dmc-representation-india` ×92 and ~110 other legacy URLs); now point at the final URL |
| Host / protocol / `index.html` | `http`→`https`, apex→`www` and `/index.html`→`/` are not defined in this repo (Cloudflare zone and Pages behaviour); verify there |

The 113 GSC URLs are retired URLs (legacy `/gsa/<slug>`, `/GSA`, `.html`, apex/http variants, the `print.koonafa.com` subdomain). A redirect on a retired URL is expected, so the report clears as Google recrawls once nothing links to or lists them.

## Guardrails
- `scripts/normalize_internal_links.py` rewrites links to final URLs; CI runs it with `--check`, so a regenerated page that reintroduces a redirected link fails the build.
- Re-run it after any generator (`build_*.py`) that still emits old hrefs such as `/GSA`.

## Post-deploy checklist
1. `curl -sIL -o /dev/null -w '%{http_code} %{num_redirects} %{url_effective}\n' <url>` for each of: `https://www.koonafa.com/GSA`, `/gsa/airline-gsa-mumbai`, `/gsa/enterprise-travel-sales-india`, `/index.html`, `http://koonafa.com/`, `https://koonafa.com/`, `/gsa/cruise-gsa-india.html`. Expect one hop (`301`/`308`) to a `200`.
2. Confirm apex→`www` and `http`→`https` are single hops in Cloudflare (Redirect Rules / zone settings); `www` should be the only host that serves `200`.
3. Fetch `sitemap-index.xml` and spot-check 20 URLs per child sitemap: all `200`, no redirects.
4. Search Console: URL Inspection → Test live URL on `/gsa/`, `/gsa/india/`, `/gsa/india/enterprise-travel-sales/`; request indexing for the enriched pages.
5. Resubmit `sitemap-index.xml`; in Page indexing → "Page with redirect", keep validation running and check weekly. Remaining entries should be retired URLs only.
6. Watch "Alternative page with proper canonical" and "Duplicate, Google chose different canonical" for movement.
