"""Publish the Nepal DMC topic pages."""
from dmc_topic_pages import DestinationTopicPages

publish = DestinationTopicPages(
    slug="nepal", market="Nepal", supplier="Nepali", example="Kathmandu and Pokhara",
    section_labels=(
        "Trade sourcing and B2B packages",
        "Nepal MICE and corporate events",
        "Nepal destinations",
        "Pilgrimage and yatra logistics",
        "Transport and ground services",
        "Adventure, trekking and mountain aviation",
        "Cross-border Himalayan itineraries",
        "Specialist groups and experiences",
        "India travel trade markets",
        "Planning and compliance guides",
        "Destination and supplier comparisons",
        "India sales representation",
        "Multi-day itinerary proposals",
    ),
    representation=frozenset({3, 7, 93, 94, 96, 97}),
    sources={
        53: (
            ("Nepal Tourism Board TIMS guidance", "https://ntb.gov.np/en/plan-your-trip/before-you-come/tims-card"),
            ("Nepal Tourism Board trekking permits", "https://ntb.gov.np/en/plan-your-trip/before-you-come/trekking-permit"),
        ),
        76: (("Kathmandu airport immigration FAQ", "https://tia.immigration.gov.np/faq"),),
        77: (("Nepal Rastra Bank", "https://www.nrb.org.np/"),),
        83: (("CDC travel guidance for high altitudes", "https://wwwnc.cdc.gov/travel/page/travel-to-high-altitudes"),),
    },
).publish

if __name__ == "__main__":
    publish()
