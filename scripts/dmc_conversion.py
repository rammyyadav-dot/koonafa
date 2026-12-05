"""Shared conversion components for Koonafa's DMC trade pages."""
import json
import re
from html import escape

def heading_for(keyword):
    words = {"dmc": "DMC", "b2b": "B2B", "uae": "UAE", "usa": "USA", "uk": "UK",
             "fit": "FIT", "mice": "MICE", "in": "in", "for": "for", "and": "and"}
    return " ".join(words.get(w.lower(), w.capitalize()) for w in keyword.split())

def hero(title, subtitle, keyword, *, partner=False):
    e = escape
    buyer = "" if partner else " checked"
    rep = " checked" if partner else ""
    return f"""<section class="dmc-convert-hero" aria-labelledby="dmc-convert-title">
<div class="dmc-convert-wrap dmc-convert-layout"><div>
<p class="dmc-convert-eyebrow">KOONAFA GLOBAL · B2B TRAVEL TRADE DESK</p>
<h1 id="dmc-convert-title">{e(title)}</h1><p class="dmc-convert-subtitle">{e(subtitle)}</p>
<ul class="dmc-convert-pills" aria-label="What to expect">
<li>Trade brief review</li><li>Itemised scope and terms</li><li>Direct WhatsApp access</li>
</ul></div>
<div class="dmc-convert-card" id="fast-track"><h2>Fast-track inquiry</h2>
<form data-dmc-inquiry hidden>
<input type="hidden" name="primary_keyword" value="{e(keyword, quote=True)}">
<input type="hidden" name="page_url"><input type="hidden" name="utm_source"><input type="hidden" name="utm_campaign">
<fieldset data-dmc-step="1"><legend>1. Tell us what you need</legend>
<div class="dmc-convert-options">
<label><input type="radio" name="intent" value="Travel agent or MICE planner"{buyer}> Indian travel agent or MICE planner</label>
<label><input type="radio" name="intent" value="Overseas DMC seeking India representation"{rep}> Overseas DMC seeking India representation</label>
</div>
<div class="dmc-convert-fields">
<label>Destination or market<input name="destination" required maxlength="100" placeholder="e.g. Thailand"></label>
<label>Group size<select name="group_size" required><option value="">Choose a size</option><option>1–9 travellers</option><option>10–24 travellers</option><option>25–49 travellers</option><option>50+ travellers</option><option>Not applicable</option></select></label>
</div>
<button type="button" data-dmc-next class="dmc-convert-button">Continue →</button></fieldset>
<fieldset data-dmc-step="2" hidden><legend>2. Add your contact details</legend>
<div class="dmc-convert-fields">
<label>Name<input name="name" autocomplete="name" maxlength="100" required></label>
<label>Agency or company<input name="company" autocomplete="organization" maxlength="100" required></label>
<label>Work email<input type="email" name="email" autocomplete="email" maxlength="180" required></label>
<label>WhatsApp number<input type="tel" name="phone" autocomplete="tel" maxlength="24" pattern="\\+?[0-9][0-9 ]{{6,22}}" required></label>
</div>
<p>WhatsApp or your email app opens a draft. Send it there to reach the trade desk.</p>
<div class="dmc-convert-actions"><button class="dmc-convert-button" name="channel" value="whatsapp">Get Net B2B Tariff / Proposal ↗</button>
<button name="channel" value="email" class="dmc-convert-secondary">Continue by email</button>
<button type="button" data-dmc-back class="dmc-convert-secondary">Back</button></div>
</fieldset></form>
<p data-dmc-fallback><a href="https://wa.me/919172712982">WhatsApp +91 91727 12982</a> · <a href="mailto:Hello@koonafa.com">Email Koonafa</a></p>
</div></div></section>"""

def trust_strip():
    return """<section class="dmc-convert-trust" aria-label="Commercial review">
<div class="dmc-convert-wrap"><ul><li><strong>Rate basis</strong> Inclusions and exclusions reviewed</li>
<li><strong>Buyer protection</strong> Account ownership discussed before launch</li>
<li><strong>Operational handoff</strong> Confirmed with the ground team</li></ul></div></section>"""

def decision_blocks(partner=False):
    product = """<section class="dmc-convert-body" aria-labelledby="dmc-product-title">
<h2 id="dmc-product-title">Choose a programme to brief</h2><div data-dmc-tabs>
<div role="tablist" aria-label="Programme types" hidden>
<button type="button" id="dmc-tab-fit" role="tab" aria-controls="dmc-panel-fit">Fixed Series &amp; FIT</button>
<button type="button" id="dmc-tab-mice" role="tab" aria-controls="dmc-panel-mice">Corporate MICE &amp; Incentives</button>
<button type="button" id="dmc-tab-luxury" role="tab" aria-controls="dmc-panel-luxury">Luxury &amp; Weddings</button></div>
<section id="dmc-panel-fit" aria-labelledby="dmc-tab-fit"><h3>Fixed Series &amp; FIT</h3><p>Sample outline. Day 1 arrival and transfer, Day 2 guided touring, Day 3 onward travel. Confirm room basis, release dates and admission availability before quoting.</p></section>
<section id="dmc-panel-mice" aria-labelledby="dmc-tab-mice"><h3>Corporate MICE &amp; Incentives</h3><p>Specify room blocks, venue layout, AV, menus, gala timings and arrival waves. Ask for a supplier check on capacity and a weather alternative for outdoor functions.</p></section>
<section id="dmc-panel-luxury" aria-labelledby="dmc-tab-luxury"><h3>Luxury &amp; Destination Weddings</h3><p>Brief venue exclusivity, guest logistics and accommodation. Confirm exclusivity in writing alongside staffing, access and cancellation terms.</p></section>
</div><p><a href="#fast-track" data-dmc-purpose="tariff">Request current B2B tariffs and blackout dates ↗</a></p></section>"""
    representation = """<section class="dmc-convert-body" aria-labelledby="dmc-rep-title">
<h2 id="dmc-rep-title">India representation for overseas DMCs</h2>
<ul class="dmc-convert-grid"><li><strong>B2B sales coverage</strong> Define target buyers, named account owners and territories.</li>
<li><strong>Trade events and FAM trips</strong> Plan buyer meetings and practical destination training.</li>
<li><strong>Contracting and credit</strong> Agree checks, escalation and reporting responsibilities before activation.</li>
<li><strong>Co-op marketing and PR</strong> Set campaign ownership, approvals and lead follow-up.</li></ul>
<p><a href="#fast-track" data-dmc-purpose="discovery">Request a 15-minute market-entry call ↗</a></p></section>"""
    return representation + product if partner else product + representation

QUESTIONS = [
    ("How quickly can I get a custom FIT or MICE quote?", "Turnaround depends on the itinerary, travel dates and supplier availability. Share your client deadline and the trade desk can confirm what is feasible."),
    ("Can you request Jain or vegetarian meals and Hindi or English tour managers?", "Include dietary requirements and guide languages in the brief. The ground supplier confirms availability and scope for the chosen dates before those services are quoted."),
    ("How are trade rates and agency accounts protected?", "Confirm rate eligibility, onward distribution, account ownership and price visibility in the commercial terms before booking or appointing a representative."),
    ("How does an overseas DMC start India representation?", "Share your destinations, product range and target buyers. An initial discussion identifies account ownership, sales coverage, reporting and terms to agree before launch."),
]

def faq():
    items = "".join(f"<details><summary>{escape(q)}</summary><p>{escape(a)}</p></details>" for q, a in QUESTIONS)
    schema = json.dumps({"@context":"https://schema.org","@type":"FAQPage","mainEntity":[
        {"@type":"Question","name":q,"acceptedAnswer":{"@type":"Answer","text":a}} for q,a in QUESTIONS
    ]}, ensure_ascii=False).replace("<", "\\u003c")
    return f'<section class="dmc-convert-body"><h2>Trade inquiry FAQs</h2>{items}</section><script type="application/ld+json">{schema}</script>'

EXIT = """<dialog data-dmc-exit aria-labelledby="dmc-exit-title">
<h2 id="dmc-exit-title">Need a B2B rate check?</h2>
<p>Share the destination, dates and your client’s decision deadline.</p>
<a href="#fast-track" data-dmc-exit-continue>Send a priority brief ↗</a>
<form method="dialog"><button type="submit">Close</button></form></dialog>"""

def replace_hero(document, content):
    return re.sub(r'<section class="(?:hero(?:\s[^"]*)?|dmc-convert-hero)"[^>]*>.*?</section>(?:<div class="dmc-convert-wrap"><p><a href="#trade">Browse travel trade topics</a>.*?</div>)?(?:<section class="dmc-convert-trust".*?</section>)?', lambda _: content,
                  document, count=1, flags=re.S)
