"""Publish the Oman DMC topic pages."""
from dmc_topic_pages import DestinationTopicPages

DHOFAR = ("Experience Oman Dhofar and Khareef guidance", "https://experienceoman.om/en/destinations/dhofar")
publish = DestinationTopicPages(
    slug="oman", market="Oman", supplier="Omani", example="Muscat and Salalah",
    section_labels=(
        "Trade sourcing and B2B packages",
        "Oman MICE and corporate events",
        "Oman destinations and regional experiences",
        "Vehicles, hotels and ground services",
        "Multi-country GCC itineraries",
        "Specialist groups and experiences",
        "India travel trade markets",
        "Planning and compliance guides",
        "Destination and supplier comparisons",
        "India sales representation",
        "Multi-day itinerary proposals",
    ),
    representation=frozenset({3, 7, 93, 94, 96, 97}),
    sources={
        27: (DHOFAR,),
        59: (DHOFAR,),
        76: (
            ("Oman Foreign Ministry entry visa guidance", "https://www.fm.gov.om/en/visitors/entry-visas/"),
            ("Royal Oman Police eVisa portal", "https://evisa.rop.gov.om/"),
        ),
        79: (DHOFAR,),
        81: (
            ("Oman Meteorology flash flood guidance", "https://met.caa.gov.om/en/publication/safety-during-flash-floods-wadis/"),
            ("UK FCDO Oman safety and security guidance", "https://www.gov.uk/foreign-travel-advice/oman/safety-and-security"),
        ),
        84: (("Experience Oman mosque visitor information", "https://experienceoman.om/en/destinations/muscat/sultan-qaboos-grand-mosque/"),),
        85: (("Royal Oman Police emergency contacts", "https://www.rop.gov.om/english/contactus.aspx"),),
        90: (DHOFAR,),
    },
).publish

if __name__ == "__main__":
    publish()
