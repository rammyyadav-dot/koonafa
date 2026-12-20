"""Build the published assets with a consistent masthead on inner HTML pages."""

from collections import Counter
from functools import lru_cache
from urllib.parse import urlencode
from html import escape
from html.parser import HTMLParser
from pathlib import Path
import re
import shutil
import subprocess
from urllib.parse import urlsplit

from build_hospitality_marketing import build_hospitality
from build_koonafa_growth import build_growth
from build_india_city_events import build_india_events, load as load_india_events, city_url
from build_uae_market_events import build_uae_market_events, load as load_uae_events, city_url as uae_city_url
from build_whatsapp_widget import build_whatsapp
from build_abu_dhabi_events import build_events
from gsa_india_images import applies_to as is_india_gsa, enrich as enrich_india_gsa
from gsa_network_imagery import apply_photo, load_photos, photo_pages

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / ".site-build"
REFERENCE_PAGES = {"index.html", "global.html", "global/index.html", "DMC.html"}
HEADER_CLASSES = {"mast", "headbar", "site-header", "about-header", "kw-header"}
NAV_LINKS = (
    ("/", "Home"),
    ("/About", "About"),
    ("/global#sectors", "Sectors"),
    ("/hospitality-marketing/", "Marketing Services"),
    ("/global/destination-marketing/", "Destination Marketing"),
    ("/global/hotel-distribution/#service-menu", "Revenue & Distribution"),
    ("/global", "Global"),
    ("/GSA", "GSA"),
    ("/DMC", "India DMC Rep"),
    ("/reports-and-resources/", "Reports & Resources"),
)
VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "param", "source", "track", "wbr"}


def route(path):
    return "/" + path.removesuffix("index.html").removesuffix(".html")


def url_key(href, current):
    parsed = urlsplit(href)
    if parsed.netloc and parsed.netloc not in {"www.koonafa.com", "koonafa.com"}:
        return href
    path = parsed.path or current
    return path.removesuffix("/index.html").removesuffix(".html").rstrip("/").lower() + (
        "#" + parsed.fragment if parsed.fragment else ""
    )


class Page(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=False)
        self.offsets = [0] + [match.end() for match in re.finditer("\n", html)]
        self.body = None
        self.head_end = None
        self.masthead = None
        self.masthead_end = None
        self.legacy_menus = []
        self.main = None
        self.redirect = False
        self.stack = []
        self.feed(html)

    def source_offset(self):
        row, column = self.getpos()
        return self.offsets[row - 1] + column

    def handle_starttag(self, tag, attrs):
        attributes = dict(attrs)
        start = self.source_offset()
        end = start + len(self.get_starttag_text())
        classes = set((attributes.get("class") or "").split())
        identity = attributes.get("id")
        if tag == "meta" and (attributes.get("http-equiv") or "").lower() == "refresh":
            self.redirect = True
        elif tag == "body":
            self.body = end
        elif tag == "main" and self.main is None:
            self.main = end

        if self.body is not None and self.main is None:
            if identity in {"mobileMenu", "menuOverlay"}:
                self.legacy_menus.append((start, end))
            if self.masthead is None and (
                (tag == "header" and (identity == "header" or classes & HEADER_CLASSES or not classes))
                or (tag == "nav" and (identity in {"navbar", "mainNav"} or not classes))
            ):
                self.masthead = (start, end)
        if tag not in VOID_TAGS:
            self.stack.append((tag, start))

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID_TAGS:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag == "head":
            self.head_end = self.source_offset()
        for index in range(len(self.stack) - 1, -1, -1):
            open_tag, start = self.stack[index]
            if open_tag == tag:
                del self.stack[index:]
                if self.masthead and start == self.masthead[0]:
                    self.masthead_end = self.source_offset()
                break


class HeaderLinks(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.links = []
        self.href = None
        self.label = []
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self.href = dict(attrs).get("href")
            self.label = []

    def handle_data(self, text):
        if self.href:
            self.label.append(text)

    def handle_endtag(self, tag):
        if tag == "a" and self.href:
            label = " ".join("".join(self.label).split())
            if label:
                self.links.append((self.href, label))
            self.href = None


def section_links(html, current):
    seen = {url_key(href, current) for href, _ in NAV_LINKS}
    found = []
    for href, label in HeaderLinks(html).links:
        if not href.startswith(("/", "#", "https://www.koonafa.com/", "https://koonafa.com/", "https://wa.me/", "mailto:", "tel:")) or href.startswith("//"):
            continue
        if href == "#" or href.lower() == "#about":
            continue
        key = url_key(href, current)
        if key not in seen and key != url_key(current, current):
            found.append((href, label))
            seen.add(key)
    return found


def link_list(links, current):
    items = []
    for href, label in links:
        active = ""
        if "#" not in href and url_key(href, current) == url_key(current, current):
            active = ' aria-current="page"'
        items.append(f'<li><a href="{escape(href, quote=True)}"{active}>{escape(label)}</a></li>')
    return "".join(items)


@lru_cache(maxsize=1)
def india_event_navigation_data():
    rows, cities, _ = load_india_events(ROOT)
    labels = {r["city"]: r["display"] for r in rows}
    return [(city_url(city), labels[city]) for city in cities], sorted({r["offer"]["group"] for r in rows})


def india_navigation(current):
    city_links, groups = india_event_navigation_data()
    links = [("/india", "India overview"), ("/india/events/", "Events & MICE"), ("/india/dmc/", "India DMC"), ("/india/representation-package/", "Representation package · $250/mo")]
    items = []
    for href, label in links:
        active = ' aria-current="page"' if url_key(href,current) == url_key(current,current) else ""
        if href == "/india/events/" and current.startswith(href) and not active:
            active = ' data-active-section="true"'
        items.append(f'<a href="{href}"{active}>{escape(label)}</a>')
    categories = [
        ("/india/events/?" + urlencode({"service": group}) + "#destinations", group)
        for group in groups
    ]
    return (
        '<nav class="kg-india-nav" aria-label="India navigation">'
        '<div class="kg-india-nav-inner">' + "".join(items) +
        '<details class="kg-india-drop" name="kg-india-navigation"><summary>Destinations</summary>'
        '<div class="kg-india-panel"><ul>' + link_list(city_links,current) + '</ul></div></details>'
        '<details class="kg-india-drop" name="kg-india-navigation"><summary>Event services</summary>'
        '<div class="kg-india-panel"><ul>' + link_list(categories,current) + '</ul></div></details>'
        '</div></nav>'
    )


@lru_cache(maxsize=1)
def uae_event_navigation_data():
    rows, cities, _ = load_uae_events(ROOT)
    labels = {r["city"]: r["display"] for r in rows}
    return [(uae_city_url(city), labels[city]) for city in cities], sorted({r["offer"]["group"] for r in rows})


def uae_navigation(current):
    city_links, groups = uae_event_navigation_data()
    hub = "/global/UAE/events/"
    links = [("/global/UAE/", "UAE overview"), (hub, "Events & MICE"), ("/global/UAE/dubai/services/dmc-tmc/", "UAE DMC"), ("/global/UAE/abu-dhabi/events/", "Abu Dhabi event calendar"), ("/global/gulf-representation/", "Gulf representation · $350/mo")]
    items = []
    for href, label in links:
        active = ' aria-current="page"' if url_key(href,current) == url_key(current,current) else ""
        if href == hub and current.startswith(href) and not active:
            active = ' data-active-section="true"'
        items.append(f'<a href="{href}"{active}>{escape(label)}</a>')
    categories = [(hub + "?" + urlencode({"service": group}) + "#destinations", group) for group in groups]
    return ('<nav class="kg-india-nav" aria-label="UAE navigation"><div class="kg-india-nav-inner">' + "".join(items) +
        '<details class="kg-india-drop" name="kg-india-navigation"><summary>Destinations</summary>'
        '<div class="kg-india-panel"><ul>' + link_list(city_links,current) + '</ul></div></details>'
        '<details class="kg-india-drop" name="kg-india-navigation"><summary>Event services</summary>'
        '<div class="kg-india-panel"><ul>' + link_list(categories,current) + '</ul></div></details></div></nav>')


def gulf_navigation(current):
    markets = [("/global/gulf-representation/", "Gulf overview"), ("/global/gulf-representation/uae/", "UAE"), ("/global/gulf-representation/dubai/", "Dubai"),
               ("/global/gulf-representation/oman/", "Oman"), ("/global/gulf-representation/qatar/", "Qatar"), ("/global/gulf-representation/saudi-arabia/", "Saudi Arabia"),
               ("/global/gulf-representation/kuwait/", "Kuwait"), ("/global/gulf-representation/bahrain/", "Bahrain")]
    items = "".join(f'<a href="{href}"{" aria-current=\"page\"" if url_key(href, current) == url_key(current, current) else ""}>{escape(label)}</a>' for href, label in markets)
    return ('<nav class="kg-india-nav" aria-label="Gulf representation navigation"><div class="kg-india-nav-inner">' + items +
            '<a href="/oman">Oman hotel hub</a><a href="/saudi-arabia">Saudi Arabia hotel hub</a><a href="/kuwait">Kuwait hotel hub</a><a href="/qatar">Qatar hotel hub</a><a href="/global/UAE/">UAE hospitality hub</a><a href="/india/representation-package/">India package</a></div></nav>')


def qatar_navigation(current):
    links = [("/qatar", "Qatar overview"), ("/qatar/representation/", "Sales & representation"), ("/qatar/digital-marketing/", "Digital marketing"),
             ("/qatar/revenue-distribution/", "Revenue & distribution"), ("/qatar/guides/", "Guides"), ("/qatar/destinations/", "Destinations"),
             ("/global/gulf-representation/qatar/", "Representation package · $350/mo")]
    items = "".join(
        f'<a href="{href}"' + (' aria-current="page"' if url_key(href, current) == url_key(current, current)
        else ' data-active-section="true"' if href != "/qatar" and current.startswith(href) else "") + f'>{escape(label)}</a>'
        for href, label in links)
    return '<nav class="kg-india-nav" aria-label="Qatar navigation"><div class="kg-india-nav-inner">' + items + '</div></nav>'


def oman_navigation(current):
    links = [("/oman", "Oman overview"), ("/oman/representation/", "Sales & representation"), ("/oman/digital-marketing/", "Digital marketing"),
             ("/oman/revenue-distribution/", "Revenue & distribution"), ("/oman/guides/", "Guides"), ("/oman/destinations/", "Destinations"),
             ("/global/gulf-representation/oman/", "Representation package · $350/mo")]
    items = "".join(
        f'<a href="{href}"' + (' aria-current="page"' if url_key(href, current) == url_key(current, current)
        else ' data-active-section="true"' if href != "/oman" and current.startswith(href) else "") + f'>{escape(label)}</a>'
        for href, label in links)
    return '<nav class="kg-india-nav" aria-label="Oman navigation"><div class="kg-india-nav-inner">' + items + '</div></nav>'


def saudi_navigation(current):
    links = [("/saudi-arabia", "Saudi Arabia overview"), ("/saudi-arabia/representation/", "Sales & representation"), ("/saudi-arabia/digital-marketing/", "Digital marketing"),
             ("/saudi-arabia/revenue-distribution/", "Revenue & distribution"), ("/saudi-arabia/guides/", "Guides"), ("/saudi-arabia/destinations/", "Destinations"),
             ("/global/gulf-representation/saudi-arabia/", "Representation package · $350/mo")]
    items = "".join(
        f'<a href="{href}"' + (' aria-current="page"' if url_key(href, current) == url_key(current, current)
        else ' data-active-section="true"' if href != "/saudi-arabia" and current.startswith(href) else "") + f'>{escape(label)}</a>'
        for href, label in links)
    return '<nav class="kg-india-nav" aria-label="Saudi Arabia navigation"><div class="kg-india-nav-inner">' + items + '</div></nav>'


def kuwait_navigation(current):
    links = [("/kuwait", "Kuwait overview"), ("/kuwait/representation/", "Sales & representation"), ("/kuwait/digital-marketing/", "Digital marketing"),
             ("/kuwait/revenue-distribution/", "Revenue & distribution"), ("/kuwait/guides/", "Guides"), ("/kuwait/destinations/", "Destinations"),
             ("/global/gulf-representation/kuwait/", "Representation package · $350/mo")]
    items = "".join(
        f'<a href="{href}"' + (' aria-current="page"' if url_key(href, current) == url_key(current, current)
        else ' data-active-section="true"' if href != "/kuwait" and current.startswith(href) else "") + f'>{escape(label)}</a>'
        for href, label in links)
    return '<nav class="kg-india-nav" aria-label="Kuwait navigation"><div class="kg-india-nav-inner">' + items + '</div></nav>'


def masthead(current):
    links = link_list(NAV_LINKS, current)
    india = current == "/india" or current.startswith("/india/")
    uae = current.startswith("/global/UAE/")
    gulf = current.startswith("/global/gulf-representation")
    qatar = current == "/qatar" or current.startswith("/qatar/")
    oman = current == "/oman" or current.startswith("/oman/")
    saudi = current == "/saudi-arabia" or current.startswith("/saudi-arabia/")
    kuwait = current == "/kuwait" or current.startswith("/kuwait/")
    regional = " kg-inner-masthead-india" if india or uae or gulf or qatar or oman or saudi or kuwait else ""
    india_nav = india_navigation(current) if india else uae_navigation(current) if uae else gulf_navigation(current) if gulf else qatar_navigation(current) if qatar else oman_navigation(current) if oman else saudi_navigation(current) if saudi else kuwait_navigation(current) if kuwait else ""
    return f'''<div class="kg-inner-masthead{regional}" role="banner">
  <div class="kg-inner-masthead-bar">
    <a class="kg-inner-brand" href="/global" aria-label="Koonafa Global">
      <span class="kg-inner-wordmark">KOONAFA</span>
      <span class="kg-inner-tagline">Global Hospitality &amp; Tourism<br>Marketing &amp; Representation</span>
    </a>
    <div class="kg-inner-desktop" role="navigation" aria-label="Main navigation"><ul>{links}</ul></div>
    <details class="kg-inner-mobile"{' name="kg-india-navigation"' if india or uae or gulf or qatar or oman or saudi or kuwait else ''}>
      <summary><span class="kg-inner-menu-icon" aria-hidden="true"></span>Menu</summary>
      <div class="kg-inner-menu-panel" role="navigation" aria-label="Main navigation"><ul>{links}</ul></div>
    </details>
  </div>
  {india_nav}
</div>
'''


def transform(html, path):
    if path in REFERENCE_PAGES:
        return html, "reference"
    page = Page(html)
    if page.redirect:
        return html, "redirect"
    if page.head_end is None or page.body is None:
        return html, "fragment"
    if "data-kg-legacy-masthead" in html or 'class="kg-inner-masthead"' in html:
        raise ValueError(f"Already generated: {path}")

    current = route(path)
    inserts = [(page.head_end, '<link rel="stylesheet" href="/inner-masthead.css">\n')]
    anchor = page.masthead[0] if page.masthead else page.body
    inserts.append((anchor, "\n" + masthead(current)))
    if page.masthead:
        hidden = [page.masthead, *page.legacy_menus]
        for start, end in hidden:
            inserts.append((end - 1, " data-kg-legacy-masthead" if start == anchor else " data-kg-legacy-menu"))
        if page.masthead_end is None:
            raise ValueError(f"Unclosed masthead: {path}")
        locals_ = section_links(html[anchor:page.masthead_end], current)
        if locals_:
            # Keep the regional and in-page destinations available away from the global masthead.
            body_end = re.search(r"</main\s*>", html, flags=re.I) if page.main is not None else None
            if not body_end:
                body_end = re.search(r"</body\s*>", html, flags=re.I)
            if body_end:
                inserts.append((body_end.start(), '<details class="kg-inner-section-links"><summary>Explore this section</summary>'
                                f'<ul>{link_list(locals_, current)}</ul></details>\n'))
    for offset, markup in sorted(inserts, reverse=True):
        html = html[:offset] + markup + html[offset:]
    return html, "inner"


def build():
    tracked = subprocess.check_output(["git", "ls-files", "-z"], cwd=ROOT).decode().split("\0")
    counts = Counter()
    network_photos = load_photos()
    network_pages = photo_pages()
    for name in filter(None, tracked):
        relative = Path(name)
        if relative.parts[0] in {OUTPUT.name, ".github", "scripts"}:
            continue
        source = ROOT / relative
        if not source.is_file():
            continue
        destination = OUTPUT / relative
        destination.parent.mkdir(parents=True, exist_ok=True)
        if source.suffix.lower() == ".html":
            original = source.read_bytes()
            result, category = transform(original.decode("utf-8"), name)
            if category == "inner" and is_india_gsa(name):
                result = enrich_india_gsa(result, name)
                counts["india_gsa_images"] += 1
            if category == "inner" and name in network_pages:
                result = apply_photo(result, "/" + name.removesuffix("index.html"), network_photos)
                counts["gsa_network_images"] += 1
            destination.write_bytes(result.encode("utf-8"))
            counts[category] += 1
        else:
            shutil.copyfile(source, destination)
    if counts["inner"] == 0:
        raise RuntimeError("No inner HTML pages were prepared")
    if counts["gsa_network_images"] != len(network_pages):
        raise RuntimeError("GSA image coverage does not match the canonical sitemap")
    print("Navigation build:", dict(counts))
    build_events(ROOT, OUTPUT, transform)
    build_hospitality(ROOT, OUTPUT, transform)
    build_growth(ROOT, OUTPUT, transform)
    build_india_events(ROOT, OUTPUT, transform)
    build_uae_market_events(ROOT, OUTPUT, transform)
    build_whatsapp(OUTPUT)


if __name__ == "__main__":
    build()




