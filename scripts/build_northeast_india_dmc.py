"""Publish Northeast India DMC topics on their canonical destination routes."""
import re

from build_dmc_destinations import ROOT, write
from dmc_topic_pages import DestinationTopicPages

SIKKIM_DARJEELING = "/global/representation/dmc-destinations/sikkim-darjeeling/"
ARUNACHAL = ("Arunachal Pradesh official permit portal", "https://eilp.arunachal.gov.in/")
SIKKIM = ("Sikkim Tourism permits by district", "https://www.sikkimtourism.gov.in/pap")
KAZIRANGA = ("Assam Forest Department Kaziranga information", "https://forest.assam.gov.in/how-to/reach-kaziranga-national-park")
NORTHEAST = DestinationTopicPages(
    slug="northeast-india", market="North East", supplier="Northeast India",
    example="Guwahati, Shillong and Kaziranga",
    section_labels=(
        "Trade sourcing and B2B packages",
        "Northeast India MICE and corporate events",
        "States and regional experiences",
        "Pilgrimage and spiritual circuits",
        "Vehicles, properties and ground services",
        "Multi-state and cross-border routes",
        "Specialist groups and experiences",
        "India travel trade markets",
        "Planning and compliance guides",
        "Destination and supplier comparisons",
        "Hospitality and trade representation",
        "Multi-day itinerary proposals",
    ),
    representation=frozenset({3, 7, 93, 94, 96, 97}),
    sources={
        28: (ARUNACHAL,),
        29: (SIKKIM,),
        30: (KAZIRANGA,),
        32: (("Nagaland official Inner Line Permit information", "https://ilp.nagaland.gov.in/ilp/apply"),),
        36: (("Mizoram Tourism entry information", "https://tourism.mizoram.gov.in/page/entry-formality"),),
        38: (SIKKIM,),
        39: (SIKKIM,),
        48: (ARUNACHAL, SIKKIM),
        55: (("Bhutan Immigration entry permit guidance", "https://www.immi.gov.bt/route-permit/"),),
        76: (
            ARUNACHAL, SIKKIM,
            ("Ministry of Home Affairs protected and restricted area guidance",
             "https://www.mha.gov.in/sites/default/files/FAQs-onPAPandRAP.pdf"),
        ),
        83: (KAZIRANGA,),
        85: (("CDC health guidance for high-altitude travel", "https://wwwnc.cdc.gov/travel/page/travel-to-high-altitudes"),),
    },
    existing_topics=frozenset({SIKKIM_DARJEELING}),
)


def publish():
    canonical_headings = (
        (NORTHEAST.hub, NORTHEAST.label, "north east dmc in india"),
        (SIKKIM_DARJEELING, "Sikkim, Darjeeling and Kalimpong DMC", "sikkim &amp; darjeeling kalimpong tour dmc india"),
    )
    for route, heading, keyword in canonical_headings:
        path = ROOT / route.strip("/") / "index.html"
        document = path.read_text(encoding="utf-8")
        document = re.sub(r'(<h1 id="dmc-convert-title">)[^<]*', lambda m: m[1] + heading, document, count=1)
        document = re.sub(r'(name="primary_keyword" value=")[^"]*', lambda m: m[1] + keyword, document, count=1)
        write(path, document)
    NORTHEAST.publish()


if __name__ == "__main__":
    publish()
