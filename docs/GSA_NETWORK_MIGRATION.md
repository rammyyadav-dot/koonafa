# Global GSA migration

The public directory is /gsa/. Country and city hubs link to canonical service pages. National coverage and cross-border guides have separate destinations. The deployment uses exact permanent redirects from inventoried legacy URLs. [Redirect mapping](GSA_NETWORK_REDIRECTS.csv)

## Search intent and localisation

- City hubs cover city-wide commercial representation. Service pages cover a single mandate. National pages cover engagements spanning multiple source markets. In particular, the national India hotel page redirects to the India hotel page and Mumbai has its own page.
- The UAE, India, Saudi Arabia, Qatar and Oman country hubs form one reciprocal English hreflang family. The global hub is its x-default. City and vertical pages use their own canonicals because hreflang country codes cannot distinguish Dubai from Abu Dhabi.
- Each city has an authored gateway, buyer profile, scoping checkpoint and corridor. Organisation markup identifies the area served and uses the existing general Koonafa email. Local office addresses and telephone numbers require verification before insertion.
- The broad Dubai landing URL redirects to the Dubai GSA hub as requested. Its general services directory remains linked from the city hub. Other non-GSA regional sections keep their existing URLs.
- The new sitemap is registered in the sitemap index. Validate legacy 301s, source-to-target equivalence and canonical sitemap responses on the deployed host before submitting the sitemap in Search Console.

## Regeneration

Run the existing editorial builders first, then `python -B scripts/build_gsa_network.py` and `python -B tests/gsa_network.py`. The previous page files remain available as editorial source inputs. The hosting redirect rules take precedence on their legacy public paths.
