"""Publish the UK DMC topic pages."""
from dmc_topic_pages import DestinationTopicPages

publish = DestinationTopicPages(
    slug="uk", market="UK", supplier="UK", example="London and Edinburgh",
    section_labels=(
        "Trade sourcing and B2B packages",
        "UK MICE and corporate events",
        "UK destinations",
        "Transport, accommodation and ground services",
        "Multi-country UK and Europe itineraries",
        "Specialist groups and experiences",
        "India travel trade markets",
        "Planning and compliance guides",
        "Destination and supplier comparisons",
        "India sales representation",
        "Multi-day itinerary proposals",
    ),
    representation=frozenset({3, 7, 93, 94, 96, 97}),
    sources={
        51: (("GOV.UK British–Irish Visa Scheme", "https://www.gov.uk/government/publications/british-irish-visa-scheme/british-irish-visa-scheme"),),
        58: (("Wimbledon official ticket guidance", "https://help.wimbledon.com/hc/en-gb/articles/15474175030300-How-can-I-purchase-tickets-for-The-Championships"),),
        76: (
            ("GOV.UK visa checker", "https://www.gov.uk/check-uk-visa"),
            ("GOV.UK Standard Visitor visa guidance", "https://www.gov.uk/standard-visitor/overview"),
        ),
        81: (("Transport for London vehicle and ULEZ guidance", "https://tfl.gov.uk/modes/driving/ultra-low-emission-zone"),),
        83: (
            ("GOV.UK visa checker", "https://www.gov.uk/check-uk-visa"),
            ("GOV.UK ETA guidance", "https://www.gov.uk/eta"),
        ),
        85: (("National Rail luggage guidance", "https://www.nationalrail.co.uk/on-the-train/luggage/"),),
    },
    existing_topics=frozenset({"/global/representation/dmc-destinations/london/"}),
).publish

if __name__ == "__main__":
    publish()
