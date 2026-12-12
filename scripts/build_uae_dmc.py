"""Publish the UAE DMC hub and link its emirate pillars."""
import csv
import json

from build_dmc_destinations import HOST, HUB, ROOT, update_block, write
from build_uae_gsa import link
from dmc_topic_pages import DestinationTopicPages

DUBAI = "/gsa/india/middle-east-dmc-representation/"
UAE = DestinationTopicPages(
    slug="uae", market="UAE", supplier="UAE",
    example="Dubai, Abu Dhabi and Sharjah",
    section_labels=(
        "Emirate trade desks and B2B packages",
        "UAE MICE and corporate events",
        "Dubai attractions and experiences",
        "Abu Dhabi attractions and experiences",
        "Sharjah cultural experiences",
        "Transport, accommodation and ground services",
        "Multi-emirate and GCC itineraries",
        "Specialist groups and experiences",
        "India travel trade markets",
        "Planning and compliance guides",
        "Destination and supplier comparisons",
        "India sales representation",
        "Multi-day itinerary proposals",
    ),
    representation=frozenset({7, 8, 93, 94, 96, 97}),
    sources={
        18: (("UAE government business licence verification",
              "https://u.ae/en/information-and-services/business/important-digital-services/inquire-about-licences-names-and-activities"),),
        76: (
            ("UAE government visa eligibility",
             "https://u.ae/en/information-and-services/visa-and-emirates-id/Visa-information/do-you-need-an-entry-permit-or-a-visa-to-enter-the-uae"),
            ("UAE government entry permit application channels",
             "https://u.ae/en/information-and-services/visa-and-emirates-id/Apply-and-track-visa/where-to-apply-for-entry-permits-or-visas"),
        ),
        81: (("Dubai Tourism Dirham fee legislation",
              "https://dlp.dubai.gov.ae/Legislation%20Reference/2020/"
              "Administrative%20Resolution%20No.%20%282%29%20of%202020%20Prescribing%20the%20Rules%20for%20Calculating%2C%20Collecting%2C%20and%20Paying%20the%20Tourism%20Dirham%20Fee%20in%20the%20Emirate%20of%20Dubai.html"),),
        83: (("Visit Dubai Ramadan guidance", "https://www.visitdubai.com/en/articles/how-to-experience-ramadan-in-dubai"),),
        84: (("UAE government emergency contacts", "https://u.ae/en/Media/Emergencies"),),
    },
    existing_topics=frozenset({DUBAI}),
    new_hub=True,
    core_schema_last=18,
)


def publish():
    UAE.publish()
    directory = ROOT / HUB.strip("/") / "index.html"
    write(directory, update_block(directory.read_text(encoding="utf-8"), "UAE TRADE DIRECTORY LINK",
                                  '<section class="wrap dmc-directory" aria-labelledby="uae-trade-directory">'
                                  '<h2 id="uae-trade-directory">UAE travel trade</h2>'
                                  f'<p>{link(UAE.label, UAE.hub)} · Dubai, Abu Dhabi and Sharjah ground services.</p></section>',
                                  "</main>"))

    dubai = ROOT / DUBAI.strip("/") / "index.html"
    document = dubai.read_text(encoding="utf-8")
    organisation = {"@context": "https://schema.org", "@type": ["Organization", "TravelAgency"],
                    "@id": HOST + "/#organization", "name": "Koonafa Global", "url": HOST + "/",
                    "email": "Hello@koonafa.com"}
    document = update_block(document, "UAE DMC ORGANISATION",
                            '<script type="application/ld+json">' + json.dumps(organisation) + "</script>",
                            "</head>")
    write(dubai, document.replace('<!-- UAE EXISTING TOPIC START -->\n<div class="wrap content">',
                                  '<!-- UAE EXISTING TOPIC START -->\n<div class="gsa-network-content">'))

    with (ROOT / "config/uae-keyword-map.tsv").open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file, delimiter="\t"))
    emirates = tuple(zip(("dubai", "abu dhabi", "sharjah"), rows[1:4], strict=True))
    for row in rows[4:]:
        topic = row["primary_keyword"]
        anchors = [link(pillar["h1"], pillar["path"]) for name, pillar in emirates if name in topic]
        if anchors:
            path = ROOT / row["path"].strip("/") / "index.html"
            write(path, update_block(path.read_text(encoding="utf-8"), "EMIRATE TRADE DESKS",
                                     '<nav class="wrap" aria-label="Emirate trade desks"><p>'
                                     + " · ".join(anchors) + "</p></nav>", "</main>"))


if __name__ == "__main__":
    publish()
