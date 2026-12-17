"""Validate generated growth pages after the site's normal publication build."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import json
import re
import xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/".site-build"
rows=json.loads((ROOT/"config/koonafa-growth-plan.json").read_text())
assert len(rows)==100
assert len({r['keyword'].casefold() for r in rows})==len({r['url'] for r in rows})==100
class Links(HTMLParser):
    def __init__(self,html):
        super().__init__();self.links=[];self.canon=[];self.feed(html)
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=='a' and d.get('href'):self.links.append(d['href'])
        if tag=='link' and d.get('rel')=='canonical':self.canon.append(d.get('href'))
def path(url):
    return OUT/(url.strip('/')+'/index.html' if url.endswith('/') else url.strip('/')+'.html')
for r in rows:
    p=path(r['url']); assert p.is_file(),r['url']
    html=p.read_text(); assert r['id'] and 'kg-growth-panel' in html,r['id']
    parsed=Links(html)
    assert len(parsed.canon)==1,(r['id'],parsed.canon)
    assert len(r['title'])<60 and len(r['tagline'].split())<12
    if not r['reuse']:
        assert parsed.canon==['https://www.koonafa.com'+r['url']],r['id']
        assert len(re.findall(r'<h1(?:\s|>)',html,re.I))==1
        assert 'name="twitter:card"' in html and 'property="og:description"' in html
        assert 'data-growth-enquiry' in html
        for link in parsed.links:
            if link.startswith('/') and link.rstrip('/') in {p['url'].rstrip('/') for p in rows}:
                assert path(link).exists(),link
sitemap=ET.parse(OUT/'sitemap-koonafa-growth.xml')
locs=[el.text for el in sitemap.iter() if el.tag.endswith('}loc')]
assert len(locs)==81 and len(set(locs))==81
for loc in locs: assert path(urlsplit(loc).path).exists(),loc
assert 'sitemap-koonafa-growth.xml' in (OUT/'sitemap-index.xml').read_text()
for img in ['/global/media/koonafa-global-beach.jpg','/global/media/networking-1.webp','/global/media/networking-3.webp','/global/media/networking-5.webp','/hero-infinity-pool.png','/hero-beach-resort.png','/palm-jumeirah.webp']:
    assert (OUT/img.lstrip('/')).is_file(),img
assert '4,166.67' in path('/insights-pricing/hotel-marketing-budget-calculator/').read_text()
assert (OUT/'hotel-marketing-plan-template.csv').is_file()
print('PASS: 100 intent owners, 81 new sitemap entries, metadata, linked related pages and assets')
