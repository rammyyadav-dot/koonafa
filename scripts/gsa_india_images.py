"""Place the supplied India photography within the GSA directory."""

from html import escape
from pathlib import PurePosixPath
import re
from urllib.parse import quote

TAJ = ("India Marketing Image.jpg", "Taj Mahal reflected in the central garden pool", "Taj Mahal, Agra", "50% 54%")
GARDEN = ("India Marketing Image1.avif", "Domed heritage monument beyond a landscaped garden", "Heritage architecture in India", "50% 72%")
FORT = ("India Marketing Image2.avif", "Colourful scene in an Indian hill fort courtyard", "Heritage courtyard in India", "50% 42%")
LAKE = ("amit-jain-hcRK-x_H21g-unsplash.jpg", "Small boats on a lake against a mountain skyline", "Lakeside travel in India", "50% 49%")
MUMBAI = ("avijeet-si-DX6363L6m5o-unsplash.jpg", "Birds in flight around the Gateway of India", "Gateway of India, Mumbai", "50% 57%")
TEMPLE = ("corridor-rameshwaram-temple-rameswarm-rameshwar-tamil-nadu-india-indian-corridor-.webp",
          "Carved stone pillars and a painted ceiling in the Rameswaram temple corridor",
          "Rameswaram, Tamil Nadu", "50% 50%")
MUMBAI_EVENING = ("sarang-pande-k3SHcT9zGkE-unsplash.jpg", "Gateway of India under a pink and blue evening sky",
                  "Mumbai waterfront", "50% 53%")

HERO = re.compile(r'<section\b[^>]*\bclass="(?:hero|kb-hero|dmc-convert-hero)(?:\s[^"]*)?"[^>]*>.*?</section>', re.I | re.S)


def applies_to(path):
    parts = PurePosixPath(path).parts
    return parts[0] == "gsa" and (
        len(parts) == 2 or (len(parts) >= 3 and parts[1] == "representation")
    )


def select_photo(path, hero):
    slug = path.lower()
    if "mumbai" in slug:
        return MUMBAI_EVENING
    if "delhi" in slug or "boutique-hotel" in slug:
        return GARDEN
    if any(topic in slug for topic in ("museum", "culture", "tourism-board", "destination-marketing", "tourism-trade-pr", "fam-trip")):
        return TEMPLE
    if any(topic in slug for topic in ("wedding", "incentive", "luxury-event")):
        return FORT
    if any(topic in slug for topic in ("cruise", "yacht", "mobility", "lakes", "water-sports", "safari", "sustainab", "wildlife", "adventure", "ski-resort", "beach-villa", "maldives")):
        return LAKE
    if any(category in hero for category in (
        "AVIATION REPRESENTATION", "CORPORATE TRAVEL REPRESENTATION",
        "MOBILITY REPRESENTATION", "DISTRIBUTION TECHNOLOGY", "MICE &amp; EVENTS REPRESENTATION",
    )):
        return MUMBAI
    if "HOSPITALITY REPRESENTATION" in hero:
        return GARDEN
    return TAJ


def image_markup(photo, *, hero=False):
    filename, alt, caption, focus = photo
    src = "/" + quote(filename)
    if hero:
        return f'<img class="kg-gsa-lead-photo" src="{src}" alt="" fetchpriority="high" decoding="async">'
    return (
        '<figure class="kg-gsa-market-photo">'
        f'<img src="{src}" alt="{escape(alt, quote=True)}" loading="lazy" decoding="async" style="object-position:{focus}">'
        f'<figcaption>{escape(caption)}</figcaption></figure>'
    )


def enrich(html, path):
    if not applies_to(path):
        return html
    hero = HERO.search(html)
    if not hero:
        raise ValueError(f"Could not locate India GSA hero: {path}")
    if path == "gsa/index.html":
        opener = hero.group().index(">") + hero.start() + 1
        start = html[hero.start():opener].replace('class="hero"', 'class="hero kg-gsa-photo-lead"', 1)
        html = html[:hero.start()] + start + image_markup(TAJ, hero=True) + html[opener:]
    else:
        photo = select_photo(path, hero.group())
        html = html[:hero.end()] + "\n" + image_markup(photo) + "\n" + html[hero.end():]
    return html.replace("</head>", '<link rel="stylesheet" href="/gsa-india-photos.css">\n</head>', 1)
