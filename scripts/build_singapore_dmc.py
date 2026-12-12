"""Publish the Singapore DMC topic pages."""
from dmc_topic_pages import DestinationTopicPages

publish = DestinationTopicPages(
    slug="singapore", market="Singapore", supplier="Singapore",
    example="Marina Bay and Sentosa",
    section_labels=(
        "Trade sourcing and B2B packages",
        "Singapore MICE and corporate events",
        "Attractions and neighbourhoods",
        "Cruises and yacht charters",
        "Transport, hotels and ground services",
        "Multi-country ASEAN itineraries",
        "Specialist groups and experiences",
        "India travel trade markets",
        "Planning and compliance guides",
        "Destination and supplier comparisons",
        "India sales representation",
        "Multi-day itinerary proposals",
    ),
    representation=frozenset({3, 7, 93, 94, 96, 97}),
    sources={
        15: (("Singapore Tourism Board travel agent directory", "https://trust.stb.gov.sg/s/ta-directory"),),
        35: (("Singapore Customs tourist refund guidance", "https://www.customs.gov.sg/at-customs/departing-singapore/"),),
        76: (
            ("ICA visa and entry requirements", "https://www.ica.gov.sg/information-and-e-services/entry-and-departure/entering-singapore/visa-guidelines"),
            ("ICA visitor and SG Arrival Card guidance", "https://www.ica.gov.sg/about-ica/news-and-publications/public-advisories/visiting-singapore"),
        ),
        83: (
            ("Singapore Customs prohibited and controlled goods", "https://www.customs.gov.sg/at-customs/arriving-in-singapore/prohibited-controlled-goods/"),
            ("Health Sciences Authority vaping rules", "https://www.hsa.gov.sg/tobacco-regulation/vaping-enforcement/"),
        ),
    },
).publish

if __name__ == "__main__":
    publish()
