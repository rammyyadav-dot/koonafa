"""Build hotel revenue management service pages and market navigation."""
import json
from html import escape

from build_uae_gsa import update_block
from build_uae_hotel_ota import ROOT, HOST, link, render

TOPICS = json.loads((ROOT / "config/hotel-revenue-management.json").read_text(encoding="utf-8"))
BY_PATH = {topic["path"]: topic for topic in TOPICS}
assert len(BY_PATH) == len(TOPICS) == 4

def title(topic):
    return "Hotel Revenue Management in " + topic["market"]

def article(topic):
    scope = "".join(f"<h2>{escape(h)}</h2><p>{escape(p)}</p>" for h, p in topic["scope"])
    steps = "".join(f"<li>{escape(step)}</li>" for step in topic["workflow"])
    faq = "".join(f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>" for q, a in topic["faq"])
    return f"""<h2>What the revenue review covers</h2><p>{escape(topic["intro"])}</p>
{scope}
<h2>How the engagement starts</h2><ol class="ota-review">{steps}</ol>
<h2>Hotel revenue management FAQs</h2><div class="india-faq ota-faq">{faq}</div>"""

def related(topic):
    links = [(title(t), t["path"]) for t in TOPICS if t != topic]
    return links + [("Hotel OTA management", topic["ota"]),
                    ("Compare distribution fees", "/global/hotel-distribution/technology/channel-manager-pricing-for-hotels/#compare-fees")]

def render_market(topic):
    assert len(title(topic) + " | Koonafa") < 60 and len(topic["tagline"].split()) < 12
    return render({**topic, "type": "Country" if topic["market"] == "UAE" else "City"},
                  service={"generator": "build_hotel_revenue_markets.py", "title": title(topic), "type": "Hotel revenue and distribution management",
                           "article": article(topic), "links": related(topic),
                           "cta": "Request a revenue review",
                           "contact_title": "Discuss your hotel’s revenue and distribution",
                           "contact_copy": "Share the hotel, priority stay dates and the rates, group commitments or channel costs you want to review.",
                           "message": f"Hello Koonafa Global, I would like to discuss a hotel revenue review in {topic['market']}."})

def build():
    for topic in TOPICS[1:]:
        path = ROOT / topic["path"].strip("/") / "index.html"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(render_market(topic), encoding="utf-8")
        hub = ROOT / topic["hub"].strip("/") / "index.html"
        block = (f'<section class="section"><div class="wrap"><h2>Hotel revenue management</h2>'
                 f'<p>{link(title(topic), topic["path"])}</p></div></section>')
        hub.write_text(update_block(hub.read_text(), "HOTEL REVENUE MANAGEMENT MARKET LINK", block, "</main>"))
    sitemap = ROOT / "sitemap.xml"
    locations = "\n".join(f"  <url><loc>{HOST}{t['path']}</loc></url>" for t in TOPICS[1:])
    sitemap.write_text(update_block(sitemap.read_text(), "HOTEL REVENUE MANAGEMENT", locations, "</urlset>"))

if __name__ == "__main__":
    build()
