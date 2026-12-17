"""Validate India event city landing pages after the normal static build."""
from pathlib import Path
import csv,re,xml.etree.ElementTree as ET
from html.parser import HTMLParser
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/".site-build"
rows=list(csv.DictReader((ROOT/"config/india-city-events.tsv").open(),delimiter="\t"))
routes={r["url"] for r in rows}
assert len(rows)==len(routes)==len({r["keyword"] for r in rows})==100
cities={r["city"] for r in rows}
assert len(cities)==23
assert sum(r["reuse"]=="yes" for r in rows)==10
def page(url):return OUT/url.strip("/")/"index.html"
class Inspect(HTMLParser):
    def __init__(self,html):
        super().__init__(); self.canon=[];self.links=[];self.images=[];self.num_h1=0;self.feed(html)
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=="link" and d.get("rel")=="canonical":self.canon.append(d.get("href"))
        if tag=="a" and d.get("href"):self.links.append(d["href"])
        if tag=="img" and d.get("src"):self.images.append(d["src"])
        if tag=="h1":self.num_h1+=1
for r in rows:
    assert len(r["title"])<60 and len(r["tagline"].split())<12,r["id"]
    p=page(r["url"]);assert p.exists(),r["url"]
    html=p.read_text();parsed=Inspect(html);assert parsed.canon==["https://www.koonafa.com"+r["url"]],(r["id"],parsed.canon)
    assert "data-event-enquiry" in html and 'id="event-enquiry"' in html,r["id"]
    assert "/india/events/" in html
    assert 'aria-label="India navigation"' in html,r["id"]
    if r["reuse"]=="no":
        assert parsed.num_h1==1
        assert 'name="twitter:card"' in html and 'property="og:description"' in html
        assert 'application/ld+json' in html and 'name="robots" content="index,follow' in html
        for image in parsed.images:
            if image.startswith("/"):assert (OUT/image.lstrip("/")).exists(),image
    for href in parsed.links:
        if href.startswith("/india/events/") and "#" not in href:assert page(href).exists(),href
site=ET.parse(OUT/"sitemap-india-events.xml")
locs=[el.text for el in site.iter() if el.tag.endswith("}loc")]
assert len(locs)==len(set(locs))==114
for loc in locs:
    p=page(urlsplit(loc).path);assert p.exists(),loc
    assert Inspect(p.read_text()).canon==[loc],loc
assert "sitemap-india-events.xml" in (OUT/"sitemap-index.xml").read_text()
india=(OUT/"india.html").read_text()
assert 'India Events' in india
assert 'aria-label="India navigation"' in india
assert 'Events &amp; MICE' in india and 'Destinations</summary>' in india and 'Event services</summary>' in india
assert india.count('name="kg-india-navigation"') == 3
for group in {"Conferences","Corporate Events","Destination Management","Event Management","Exhibitions","MICE & Incentives","Private Celebrations","Production & Launches","Weddings"}:
    from urllib.parse import urlencode
    assert "/india/events/?"+urlencode({"service":group})+"#destinations" in india, group
hub=page("/india/events/").read_text()
for city in cities:
    route="/india/events/"+city.replace(" ","-")+"/"
    assert route in hub and route in india,city
    h=page(route).read_text()
    for r in rows:
        if r["city"]==city:assert r["url"] in h,r["id"]
print("PASS 100 canonical intent owners, 90 new landing pages, 23 city hubs, 114 sitemap URLs, all event images and links")
