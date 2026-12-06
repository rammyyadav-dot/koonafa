"""Apply uploaded Dubai photography to the GSA pages and social previews."""
import re
from html import escape
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parents[1]
BASE = "https://www.koonafa.com"
DUBAI_HUB = "/uae-gsa/dubai/"
TOURISM_GSA = "/global/UAE/dubai/services/tourism-gsa/"
PHOTOS = {
    "skyline": ("Dubai GSA Image 2.jpg", 1400, 867, "Downtown Dubai skyline with the Burj Khalifa"),
    "boulevard": ("Dubai GSA Image 1.jpg", 452, 678, "Palm-lined boulevard beneath the Burj Khalifa"),
    "marina": ("Dubai GSA Image 3.jpg", 639, 360, "Waterfront promenade and towers in Dubai Marina"),
    "jumeirah": ("global/UAE/gsa/media/jumeirah-waterfront.webp", 900, 1200, "Jumeirah waterfront with the Burj Al Arab"),
    "ain": ("Dubai GSA Image 6.avif", 767, 575, "Ain Dubai and the Bluewaters beachfront"),
    "palm": ("Dubai GSA Image 7.jpg", 540, 360, "Skydivers above Palm Jumeirah"),
    "metro": ("Dubai GSA Image.jpg", 408, 612, "Dubai Metro approaching the Museum of the Future"),
    "atlantis": ("dubai-palm-island-atlantis-hotel-aerial-view-.avif", 740, 415, "Aerial view of Atlantis, The Palm"),
    "bluewaters": ("m_Bluewaters_Island_dubai_1_l_348_464.webp", 464, 348, "Aerial view of Bluewaters Island and Ain Dubai"),
}
TOPICS = {
    "jumeirah": {8, 38, 40, 44, 61, 70, 85, 87},
    "atlantis": {28, 36, 62, 64, 89},
    "marina": {13, 18, 24, 26, 46, 77, 82},
    "bluewaters": {22, 69},
    "ain": {15, 66, 79, 92},
    "palm": {20, 48, 49},
    "metro": {42, 68, 84},
    "boulevard": {7, 29, 80, 90},
}
TOURISM_PHOTOS = {
    "destination-branding-agency-uae": "boulevard",
    "destination-marketing-agency-uae": "bluewaters",
    "gcc-outbound-tourism-marketing": "ain",
    "inbound-tourism-marketing-dubai": "palm",
    "middle-east-tourism-market-entry": "skyline",
    "travel-trade-representation-dubai": "marina",
}
HERO_IMAGE = re.compile(r'(<section\b[^>]*class="hero(?:\s[^"]*)?"[^>]*>(?:(?!</section>).)*?)<img\b[^>]*>', re.S)
SOCIAL_IMAGE = re.compile(r'(<meta\b[^>]*(?:name|property)="(?:og|twitter):image"[^>]*content=")[^"]*(")')


def apply_photo(path, photo):
    filename, width, height, alt = PHOTOS[photo]
    assert (ROOT / filename).is_file(), filename
    url = "/" + quote(filename)
    document = path.read_text(encoding="utf-8")
    image = (f'<img src="{url}" alt="{escape(alt, quote=True)}" width="{width}" height="{height}" '
             'decoding="async" fetchpriority="high">')
    document, count = HERO_IMAGE.subn(lambda match: match[1] + image, document, count=1)
    if not count:
        document, count = re.subn(r'(<header class="rp-hero" style="--img:url\()[^)]+(\)">)',
                                  lambda match: match[1] + url + match[2], document, count=1)
    if not count and '<header class="rp-hero">' in document:
        return False
    assert count == 1, path
    # Use a landscape JPEG preview when the hero uses portrait or web-only artwork.
    social = PHOTOS[photo] if photo in {"skyline", "marina", "palm"} else PHOTOS["skyline"]
    social_url = "/" + quote(social[0])
    document = SOCIAL_IMAGE.sub(lambda match: match[1] + BASE + social_url + match[2], document)
    for key, value in zip(("width", "height", "alt"), social[1:]):
        document = re.sub(rf'(<meta property="og:image:{key}" content=")[^"]*(")',
                          lambda match: match[1] + escape(str(value), quote=True) + match[2], document)
    path.write_text(document, encoding="utf-8")
    return True


def apply_dubai_images(rows):
    photo_by_topic = {str(topic): photo for photo, topics in TOPICS.items() for topic in topics}
    paths = {DUBAI_HUB: "skyline", TOURISM_GSA: "skyline"}
    paths.update({f"{TOURISM_GSA}{slug}/": photo for slug, photo in TOURISM_PHOTOS.items()})
    paths[f"{TOURISM_GSA}aviation-and-tourism-gsa-uae/"] = "skyline"
    paths.update({row["path"]: photo_by_topic.get(row["id"], "skyline")
                  for row in rows if row["market"] == "dubai"})
    return sum(apply_photo(ROOT / url.strip("/") / "index.html", photo) for url, photo in paths.items())
