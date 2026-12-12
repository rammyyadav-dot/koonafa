"""Publish the Arunachal Pradesh DMC hub and reuse Northeast route owners."""
from build_dmc_destinations import ROOT, update_block, write
from build_uae_gsa import link
from dmc_topic_pages import DestinationTopicPages

NORTHEAST = "/global/representation/dmc-destinations/northeast-india/"
ILP = ("Arunachal Pradesh official permit portal", "https://eilp.arunachal.gov.in/")
PAP = ("Ministry of Home Affairs protected and restricted area guidance",
       "https://www.mha.gov.in/sites/default/files/FAQs-onPAPandRAP.pdf")
TAWANG = ("Tawang District permit notices", "https://tawang.nic.in/category/order/")
ARUNACHAL = DestinationTopicPages(
    slug="arunachal-pradesh", market="Arunachal Pradesh", supplier="Arunachal",
    example="Dirang, Tawang and Ziro",
    section_labels=(
        "Trade sourcing and B2B packages",
        "Arunachal MICE and corporate events",
        "Destinations and regional circuits",
        "Monasteries, heritage and culture",
        "Vehicles, permits and ground services",
        "Multi-destination routes",
        "Specialist groups and experiences",
        "India travel trade markets",
        "Planning and compliance guides",
        "Destination and supplier comparisons",
        "Hospitality and trade representation",
        "Multi-day itinerary proposals",
    ),
    representation=frozenset({3, 7, 93, 94, 96, 97}),
    sources={
        11: (ILP, PAP),
        31: (TAWANG,),
        46: (ILP, PAP),
        47: (TAWANG,),
        54: (("Bhutan Immigration entry permit guidance", "https://www.immi.gov.bt/route-permit/"),),
        76: (ILP, ("Arunachal Pradesh 2026 Inner Line Permit Guidelines",
                   "https://printing.arunachal.gov.in/uploads/pdf/69fd9724679ee_1778226980.pdf")),
        77: (ILP, PAP),
        78: (TAWANG,),
        85: (("CDC health guidance for high-altitude travel",
              "https://wwwnc.cdc.gov/travel/page/travel-to-high-altitudes/"),),
    },
    existing_topics=frozenset(NORTHEAST + slug + "/" for slug in (
        "tawang-arunachal-pradesh-dmc-in-india",
        "tawang-monastery-buddhist-circuit-dmc-india",
        "assam-arunachal-pradesh-tawang-tour-dmc",
    )),
    new_hub=True,
)


def publish():
    ARUNACHAL.publish()
    parent = ROOT / NORTHEAST.strip("/") / "index.html"
    write(parent, update_block(parent.read_text(encoding="utf-8"), "ARUNACHAL TRADE DIRECTORY LINK",
                               '<section class="wrap dmc-directory" aria-labelledby="arunachal-trade-directory">'
                               '<h2 id="arunachal-trade-directory">Arunachal Pradesh travel trade</h2>'
                               f'<p>{link(ARUNACHAL.label, ARUNACHAL.hub)} · Trips, permits, transport and trade representation.</p>'
                               '</section>', "</main>"))


if __name__ == "__main__":
    publish()
