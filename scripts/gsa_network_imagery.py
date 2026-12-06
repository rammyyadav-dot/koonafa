"""Assign licensed, responsive photography to canonical GSA pages."""
import json
import re
from html import escape
from urllib.parse import urlsplit
from xml.etree import ElementTree

from build_uae_gsa import ROOT, link

CREDITS = ROOT / "config/gsa-network-photo-credits.json"
COUNTRY_PHOTO = {"uae": "dubai", "india": "mumbai", "saudi-arabia": "riyadh", "qatar": "doha", "oman": "muscat"}
HERO = re.compile(r'<(?P<tag>section|header)\b[^>]*class="[^"]*\b(?:hero|kb-hero|rp-hero|gsa-network-hero|dmc-convert-hero)\b[^"]*"[^>]*>.*?</(?P=tag)>', re.S)
IMAGE = re.compile(r"<img\b[^>]*>")
NETWORK_MEDIA = "GSA NETWORK PHOTOGRAPHY"


def photo_for(route, photos):
    parts = route.strip("/").split("/")
    key = parts[2] if len(parts) > 2 and parts[2] in photos else COUNTRY_PHOTO.get(parts[1] if len(parts) > 1 else "", "dubai")
    if len(parts) >= 4 or len(parts) == 3 and parts[2] not in photos:
        tail = parts[-1]
        themes = (
            (r"cargo|freight|cold-chain|gssa", "cargo"),
            (r"airline|aircraft|air-charter|aviation|airport-ground|bsp|ticketing", "airline"),
            (r"congress|conference|convention|event|mice|meeting|roadshow|exhibition", "conference"),
            (r"hotel|resort|consortia|hospitality|bedbank", "hospitality"),
        )
        for pattern, subject in themes:
            if subject in photos and re.search(pattern, tail):
                return subject
    return key if key in photos else "dubai"


def image_markup(key, info, *, priority=False, current=""):
    large = f"/gsa/media/{key}-1280.webp"
    small = f"/gsa/media/{key}-640.webp"
    attrs = " ".join(re.findall(r'\b(?:class|id)="[^"]+"', current))
    attrs = " " + attrs if attrs else ""
    loading = 'fetchpriority="high"' if priority else 'loading="lazy"'
    large_width = info["width"]
    small_width = info["small_width"]
    sizes = "100vw" if priority else "(max-width: 700px) calc(100vw - 32px), min(92vw, 1216px)"
    responsive = f' srcset="{small} {small_width}w, {large} {large_width}w" sizes="{sizes}"' if small_width < large_width else ""
    return (f'<img{attrs} src="{large}"{responsive} width="{large_width}" height="{info["height"]}" '
            f'alt="{escape(info["alt"], quote=True)}" decoding="async" {loading}>')


def apply_photo(document, route, photos):
    key = photo_for(route, photos)
    info = photos[key]
    license_path = info["license"].rstrip("/").split("/")
    if "unsplash.com" in info["license"]:
        license_name = "Unsplash License"
    elif "/zero/" in info["license"]:
        license_name = "CC0 " + license_path[-1]
    else:
        license_name = "CC " + license_path[-2].upper() + " " + license_path[-1]
    credit = (f'{link(info["title"], info["source"])} by {escape(info["author"])} · '
              f'{link(license_name, info["license"])} · Resized and converted to WebP')
    attribution = f'<p class="gsa-photo-credit">{credit}</p>'
    hero = HERO.search(document)
    if hero:
        existing = IMAGE.search(hero[0])
        if existing:
            if "data-gsa-hero-override" in existing[0]:
                return document
            start, end = hero.start() + existing.start(), hero.start() + existing.end()
            replacement = image_markup(key, info, priority=True, current=existing[0])
            document = document[:start] + replacement + document[end:]
            at = hero.end() + len(replacement) - (end - start)
            return document[:at] + f'<!-- {NETWORK_MEDIA} -->' + attribution + document[at:]
        # The inherited hero may render a thematic background. Keep the added photo as a separate editorial panel.
        at = hero.end()
    else:
        main = re.search(r"<main\b[^>]*>", document)
        assert main, route
        at = main.end()
    panel = (f'<!-- {NETWORK_MEDIA} --><figure class="gsa-photo-band">{image_markup(key, info)}'
             f'<figcaption class="gsa-photo-credit">{credit}</figcaption></figure>')
    return document[:at] + panel + document[at:]


def photo_pages():
    sitemap = ElementTree.parse(ROOT / "sitemap-gsa.xml")
    return {urlsplit(element.text).path.lstrip("/") + "index.html"
            for element in sitemap.findall(".//{*}loc")}


def load_photos():
    return json.loads(CREDITS.read_text(encoding="utf-8"))
