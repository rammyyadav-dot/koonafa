"""Publish the Turkey DMC topic pages."""
from dmc_topic_pages import DestinationTopicPages

publish = DestinationTopicPages(
    slug="turkey", market="Turkey", supplier="Turkish", example="Istanbul and Cappadocia",
    section_labels=(
    "Trade sourcing and B2B packages", "Turkey MICE and corporate events", "Türkiye destinations",
    "Transport, hotels and ground services", "Multi-country routes",
    "Specialist groups and experiences", "India travel trade markets", "Planning and compliance guides",
    "Destination and supplier comparisons", "India sales representation", "Multi-day itinerary proposals",
),
    representation=frozenset({3, 7, 93, 94, 96, 97}),
    sources={76: (("Türkiye Ministry of Foreign Affairs visa guidance",
                   "https://www.mfa.gov.tr/visa-information-for-foreigners.en.mfa"),)},
).publish

if __name__ == "__main__":
    publish()
