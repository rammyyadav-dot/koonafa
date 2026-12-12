"""Publish Bali trade pages and connect the existing Indonesia country hub."""
from build_dmc_destinations import ROOT, update_block, write
from dmc_topic_pages import DestinationTopicPages, update_metadata

BALI = DestinationTopicPages(
    slug="bali", market="Bali", supplier="Balinese", example="Ubud and Seminyak",
    section_labels=(
        "Trade sourcing and B2B packages",
        "Bali MICE and corporate events",
        "Bali destinations and island extensions",
        "Transport, hotels and ground services",
        "Multi-country and multi-island itineraries",
        "Specialist groups and experiences",
        "India travel trade markets",
        "Planning and compliance guides",
        "Destination and supplier comparisons",
        "India sales representation",
        "Multi-day itinerary proposals",
    ),
    representation=frozenset({3, 7, 93, 94, 96, 97}),
    sources={
        76: (
            ("Indonesian Immigration eVisa portal", "https://evisa.imigrasi.go.id/"),
            ("Bali Provincial Government tourist levy", "https://lovebali.baliprov.go.id/"),
        ),
        79: (("Indonesia Travel guidance on Bali and Nyepi", "https://www.indonesia.travel/in/en/destination/bali-nusa-tenggara/bali/bali"),),
    },
)


def publish():
    BALI.publish()
    indonesia = ROOT / "global/representation/dmc-destinations/indonesia/index.html"
    document = update_metadata(indonesia.read_text(encoding="utf-8"), {
        "seo_title": "Indonesia DMC in India | Multi-Island Ground Services",
        "tagline": "Plan Indonesia ground services across multiple islands, with local operators, transport and clear handovers between destinations.",
    })
    scope = f'''<section class="wrap dmc-directory" aria-labelledby="bali-trade-services">
<h2 id="bali-trade-services">Bali trade services</h2>
<p>Explore the <a href="{BALI.hub}">Bali DMC in India</a> directory for island-specific proposals, including
<a href="{BALI.hub}bali-mice-dmc-in-india/">Bali MICE</a> and
<a href="{BALI.hub}destination-weddings-in-bali-indian-planners/">Bali destination weddings</a>.</p>
</section>'''
    write(indonesia, update_block(document, "BALI TRADE DIRECTORY LINK", scope, "</main>"))


if __name__ == "__main__":
    publish()
