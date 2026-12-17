"""Check UAE event matrix, canonical ownership, navigation, media and campaign plan."""
from pathlib import Path
from html.parser import HTMLParser
from urllib.parse import urlsplit
import csv,xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parents[1]; OUT=ROOT/'.site-build'
HUB='/global/UAE/events/'
rows=list(csv.DictReader((ROOT/'config/uae-city-events.tsv').open(),delimiter='\t'))
assert len(rows)==len({r['keyword'] for r in rows})==len({r['url'] for r in rows})==100
assert sum(r['reuse']=='yes' for r in rows)==23
cities={r['city'] for r in rows};assert len(cities)==16
class Inspect(HTMLParser):
    def __init__(self,s):
        super().__init__();self.canon=[];self.links=[];self.img=[];self.h1=0;self.title=[];self.intitle=False;self.feed(s)
    def handle_starttag(self,t,a):
        d=dict(a)
        if t=='link' and d.get('rel')=='canonical':self.canon.append(d.get('href'))
        if t=='a' and d.get('href'):self.links.append(d['href'])
        if t=='img' and d.get('src'):self.img.append(d['src'])
        if t=='title':self.intitle=True
        if t=='h1':self.h1+=1
    def handle_endtag(self,t):
        if t=='title':self.intitle=False
    def handle_data(self,d):
        if self.intitle:self.title.append(d)
def page(url):return OUT/url.strip('/')/'index.html'
for r in rows:
    assert len(r['title'])<60 and len(r['tagline'].split())<12,r['id']
    p=page(r['url']);assert p.exists(),r
    h=p.read_text();ins=Inspect(h)
    assert ins.canon==['https://www.koonafa.com'+r['url']],(r['id'],ins.canon)
    assert ''.join(ins.title)==r['title'],(r['id'],ins.title)
    assert 'data-event-enquiry' in h and 'id="event-enquiry"' in h
    if r['reuse']=='no':
        assert ins.h1==1 and 'lang="en-AE"' in h and 'aria-label="UAE navigation"' in h
        assert 'name="twitter:card"' in h and 'property="og:description"' in h and 'application/ld+json' in h
        assert ', India' not in h
        for img in ins.img:
            if img.startswith('/'):
                assert (OUT/img.lstrip('/')).exists(),img
    for x in ins.links:
        if x.startswith(HUB) and not urlsplit(x).query and not urlsplit(x).fragment:
            assert page(x).exists(),x
h=page(HUB).read_text();assert 'data-uae-carousel' in h and 'Pause autoplay' in h
assert 'aria-label="UAE navigation"' in page('/global/UAE/').read_text()
for c in cities:
    url=HUB+('country' if c=='uae' else c.replace(' ','-'))+'/'
    assert url in h
    hc=page(url).read_text()
    for r in rows:
        if r['city']==c:assert r['url'] in hc,r
locs=[x.text for x in ET.parse(OUT/'sitemap-uae-events.xml').iter() if x.tag.endswith('}loc')]
assert len(locs)==len(set(locs))==94
for loc in locs: assert Inspect(page(urlsplit(loc).path).read_text()).canon==[loc],loc
assert 'sitemap-uae-events.xml' in (OUT/'sitemap-index.xml').read_text()
ppc=list(csv.DictReader((ROOT/'docs/KOONAFA_UAE_EVENTS_PPC_MAP.csv').open()))
assert len(ppc)==100 and len({r['Final URL'] for r in ppc})==100
assert all(not r['Verified monthly volume'] for r in ppc)
print('PASS: 100 UAE canonical intent owners, 77 new service pages, 16 collections, 94 sitemap entries, titles, links, images, navigation and PPC map')
