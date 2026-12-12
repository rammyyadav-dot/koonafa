"""Publish the China DMC hub and its topic pages."""
from build_dmc_destinations import HUB, ROOT, update_block, write
from build_uae_gsa import link
from dmc_topic_pages import DestinationTopicPages

FAIR = ("Canton Fair official buyer guide", "https://www.cantonfair.org.cn/en-US/buyerguide")
CHINA = DestinationTopicPages(
    slug="china", market="China", supplier="Chinese", example="Beijing and Shanghai",
    section_labels=(
        "Trade sourcing and B2B packages",
        "Canton Fair, MICE and business travel",
        "China destinations and attractions",
        "Rail, transport and ground services",
        "Multi-country Asia itineraries",
        "Specialist groups and experiences",
        "India travel trade markets",
        "Planning and compliance guides",
        "Destination and supplier comparisons",
        "India sales representation",
        "Multi-day itinerary proposals",
    ),
    representation=frozenset({3, 7, 93, 94, 96, 97}),
    sources={
        16: (FAIR,),
        41: (("China Railway 12306 ticket guidance", "https://www.12306.cn/en/faq.html?item=2"),),
        50: (("China government payment guide for overseas visitors", "https://english.www.gov.cn/news/202404/11/content_WS6617c858c6d0868f4e8e5f4d.html"),),
        51: (("Hong Kong Immigration pre-arrival registration for Indian nationals", "https://www.immd.gov.hk/eng/services/visas/pre-arrival_registration_for_indian_nationals.html"),),
        76: (("Chinese Embassy in India visa guidance", "https://in.china-embassy.gov.cn/eng/lsfw/qz/"),),
        81: (FAIR,),
    },
    new_hub=True,
)


def publish():
    CHINA.publish()
    directory = ROOT / HUB.strip("/") / "index.html"
    document = directory.read_text(encoding="utf-8")
    document = document.replace("Explore 100 destination and trade guides", "Explore destination and trade guides")
    write(directory, update_block(document, "CHINA TRADE DIRECTORY LINK",
                                 f'<section class="wrap dmc-directory" aria-labelledby="china-trade-directory">'
                                 f'<h2 id="china-trade-directory">China travel trade</h2>'
                                 f'<p>{link(CHINA.label, CHINA.hub)} · Canton Fair, rail, MICE and regional ground services.</p></section>',
                                 "</main>"))


if __name__ == "__main__":
    publish()
