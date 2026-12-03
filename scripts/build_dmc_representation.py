#!/usr/bin/env python3
"""Render the 100 representation pages. Each page has its own hand-written content module entry
(scripts/representation_content/*.py) and one of nine layout archetypes chosen by topic cluster.

Source rows: config/dmc-representation-100.txt   Output: /global/representation/<silo>/<keyword>/
"""
from html import escape as e
import json, re, sys
from urllib.parse import quote

sys.path.insert(0, str(__import__('pathlib').Path(__file__).parent))
from build_india import FOOTER, HOST, ROOT, SOCIAL_ALT, SOCIAL_IMAGE
import representation_content as RC

BASE = '/global/representation'
DIRECTORY_N = 100
SOURCE = ROOT / 'config/dmc-representation-100.txt'

ARCH = {  # silo -> layout archetype
    'Core DMC Representation': 'split', 'Airline, Rail & Transit Rep': 'veil', 'Aviation & Cargo GSA': 'veil',
    'Cruise, Yacht & Maritime': 'veil', 'MICE & Exhibition Rep': 'obsidian', 'Travel Trade Events & Networking': 'obsidian',
    'Hotel & Hospitality Rep': 'ledger', 'Homestays & Alternative Stays': 'ledger', 'Food, Venue & Attraction Rep': 'ledger',
    'Industry Comparisons': 'compare', 'Problem-Solving & Guides': 'playbook', 'Templates & B2B Toolkits': 'playbook',
    'Local & City-Specific Hubs': 'dossier', 'Religious & Spiritual Tourism': 'sanctuary', 'Medical & Wellness Tourism': 'sanctuary',
    'Adventure, Eco & Sports Tourism': 'sanctuary', 'Niche & Emerging Segments': 'sanctuary',
    'Hospitality Digital & SEO': 'portal', 'Hospitality & B2B Outsourcing': 'portal', 'B2B Hospitality Tech & Data': 'portal',
    'Corporate & Partner Portal': 'portal',
}
ACCENTS = ['#5B3A1E', '#8A6633', '#6B2A22', '#33402F', '#2F3B4A']  # brand brown, sandstone, oxblood, olive, slate
IMAGES = {  # silo -> candidate hero images (existing site assets)
    'dmc': '/india/media/dmc-hero-1600.webp', 'air': '/india/media/aviation-hero-1600.webp',
    'event': '/india/media/events-hero-1600.webp', 'hotel': '/india/media/hotel-hero-1600.webp',
    'tour': '/india/media/tourism-hero-1600.webp', 'trade': '/india/media/trade-hub-1600.webp',
    'beach': '/hero-beach-resort.png', 'burj': '/hero-burj-al-arab.png', 'pool': '/hero-infinity-pool.png', 'palm': '/palm-jumeirah.webp',
}
SILO_IMG = {
    'Core DMC Representation': ['dmc', 'trade', 'tour'], 'Airline, Rail & Transit Rep': ['air', 'burj'], 'Aviation & Cargo GSA': ['air', 'palm'],
    'Cruise, Yacht & Maritime': ['palm', 'beach'], 'MICE & Exhibition Rep': ['event', 'trade'], 'Travel Trade Events & Networking': ['event', 'burj'],
    'Hotel & Hospitality Rep': ['hotel', 'pool', 'beach'], 'Homestays & Alternative Stays': ['pool', 'hotel'], 'Food, Venue & Attraction Rep': ['burj', 'event'],
    'Industry Comparisons': ['trade', 'dmc'], 'Problem-Solving & Guides': ['trade', 'tour'], 'Templates & B2B Toolkits': ['trade', 'event'],
    'Local & City-Specific Hubs': ['tour', 'palm', 'trade'], 'Religious & Spiritual Tourism': ['tour', 'dmc'], 'Medical & Wellness Tourism': ['pool', 'beach'],
    'Adventure, Eco & Sports Tourism': ['tour', 'palm'], 'Niche & Emerging Segments': ['tour', 'dmc', 'hotel'],
    'Hospitality Digital & SEO': ['trade', 'burj'], 'Hospitality & B2B Outsourcing': ['trade'], 'B2B Hospitality Tech & Data': ['trade'],
    'Corporate & Partner Portal': ['burj', 'palm'],
}


def slugify(t):
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', t.lower().replace('&', ' and '))).strip('-')


def load():
    rows = []
    for line in SOURCE.read_text(encoding='utf-8').splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        n, silo, kw, lsi, intent, vol, comp, title, hook = line.split('@@')
        rows.append(dict(n=int(n), silo=silo, kw=kw, lsi=[x.strip() for x in lsi.split(',')], intent=intent, vol=vol, comp=comp,
                         title=title, hook=hook, silo_slug=slugify(silo), slug=slugify(kw)))
    return rows


def short(r): return re.sub(r'\s*\|\s*Koonafa.*$', '', r['title'])
OVERLAPS = {int(k): v for k, v in json.load(open(ROOT / 'config' / 'representation-overlaps.json')).items()}


def href(r):
    # Overlapping topics point to the existing, already-ranking page.
    return OVERLAPS.get(r['n'], path(r))


def path(r): return f"{BASE}/{r['silo_slug']}/{r['slug']}/"


def siblings(r, rows):
    same = sorted((x for x in rows if x['silo'] == r['silo'] and x['n'] != r['n']), key=lambda x: (x['n'] - r['n']) % 1000)
    return same[:4]


def render(r, rows):
    c = RC.CONTENT[r['n']]
    arch = ARCH[r['silo']]
    accent = ACCENTS[r['n'] % len(ACCENTS)]
    imgs = SILO_IMG[r['silo']]
    img = IMAGES[imgs[r['n'] % len(imgs)]]
    flip = r['n'] % 2
    title, url = short(r), HOST + path(r)
    desc = r['hook'] if len(r['hook']) <= 155 else r['hook'][:152].rsplit(' ', 1)[0] + '…'
    meta_title = r['title'] if len(r['title']) <= 60 else title
    mail = 'mailto:Hello@koonafa.com?subject=' + quote(title + ' enquiry')
    directory = next(x for x in rows if x['n'] == DIRECTORY_N)
    first_in_silo = next(x for x in rows if x['silo'] == r['silo'])
    org = HOST + '/global#organization'
    graph = [
        {'@type': 'Organization', '@id': org, 'name': 'Koonafa Global', 'url': HOST + '/global'},
        {'@type': 'Service' if r['intent'] != 'Informational' else 'Article', 'name': title, 'url': url, 'description': desc,
         **({'provider': {'@id': org}, 'serviceType': r['silo']} if r['intent'] != 'Informational' else {'author': {'@id': org}, 'headline': title})},
        {'@type': 'BreadcrumbList', 'itemListElement': [{'@type': 'ListItem', 'position': i, 'name': nme, 'item': HOST + h} for i, (nme, h) in enumerate(
            [('Global', '/global'), ('Representation', path(directory)), (r['silo'], path(first_in_silo)), (title, path(r))], 1)]},
        {'@type': 'FAQPage', 'mainEntity': [{'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in c['faq']]},
    ]
    schema = json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False).replace('<', '\\u003c')

    cta_btns = f'<a class="rp-btn" href="#brief">Appoint Your Representation Partner ↗</a><a class="rp-ghost" href="#scope">Explore Commercial Scope ↓</a>'
    lead = ''.join(f'<p>{e(p)}</p>' for p in c['lead'])
    pull = f'<blockquote class="rp-pull">{e(c["pull"])}</blockquote>'
    why = f'<h2>{e(c["why"][0])}</h2><p>{e(c["why"][1])}</p>'
    steps = ''.join(f'<li><span class="rp-n">{i:02d}</span><b>{e(t)}</b><p>{e(d)}</p></li>' for i, (t, d) in enumerate(c['steps'], 1))
    matrix = ''.join(f'<tr><th scope="row">{e(a)}</th><td>{e(b)}</td></tr>' for a, b in c['matrix'])
    checks = ''.join(f'<li>{e(x)}</li>' for x in c['checks'])
    faq = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in c['faq'])
    links = ''.join(f'<li><a href="{href(x)}"><span>{e(x["silo"])}</span>{e(short(x))} <i>↗</i></a></li>' for x in siblings(r, rows))
    links += f'<li><a href="{path(directory)}"><span>Directory</span>All representation services <i>↗</i></a></li>'
    if r['n'] in OVERLAPS:
        links += f'<li><a href="{OVERLAPS[r["n"]]}"><span>Primary page</span>Our main page on this topic <i>↗</i></a></li>'
    facts = ''
    if c.get('facts'):
        facts = '<dl class="rp-facts">' + ''.join(f'<dt>{e(a)}</dt><dd>{e(b)}</dd>' for a, b in c['facts']) + '</dl>'
    compare = ''
    if c.get('compare'):
        cp = c['compare']
        compare = (f'<div class="rp-compare-wrap"><table class="rp-compare"><thead><tr><th></th><th>{e(cp["a"])}</th><th>{e(cp["b"])}</th></tr></thead><tbody>'
                   + ''.join(f'<tr><th scope="row">{e(d)}</th><td>{e(x)}</td><td>{e(y)}</td></tr>' for d, x, y in cp['rows']) + '</tbody></table></div>')
    kicker = f'<p class="rp-kick">Koonafa Global · {e(r["silo"])}</p>'
    h1 = f'<h1 id="page-title">{e(title)}</h1>'
    hook = f'<p class="rp-hook">{e(r["hook"])}</p>'
    idx = f'<span class="rp-idx">{r["n"]:03d}<small>/100</small></span>'
    bg = f'style="--img:url({img})"'

    if arch == 'split':
        hero = f'<header class="rp-hero"><div class="wrap rp-hero-grid"><div>{kicker}{h1}{hook}<div class="rp-cta">{cta_btns}</div></div><figure class="rp-frame" {bg}>{idx}</figure></div></header>'
    elif arch in ('veil',):
        hero = f'<header class="rp-hero" {bg}><div class="rp-veil"></div><div class="wrap rp-hero-in">{kicker}{h1}{hook}<div class="rp-cta">{cta_btns}</div>{idx}</div></header>'
    elif arch == 'obsidian':
        hero = f'<header class="rp-hero"><div class="wrap">{kicker}{h1}<div class="rp-hero-row">{hook}<div class="rp-cta">{cta_btns}</div></div></div></header>'
    elif arch == 'ledger':
        hero = f'<header class="rp-hero"><div class="wrap rp-hero-grid"><aside class="rp-rail">{idx}<span>{e(r["silo"])}</span></aside><div>{kicker}{h1}{hook}<div class="rp-cta">{cta_btns}</div></div></div></header>'
    elif arch == 'compare':
        hero = f'<header class="rp-hero"><div class="wrap">{kicker}{h1}{hook}<div class="rp-cta">{cta_btns}</div></div></header>'
    elif arch == 'playbook':
        hero = f'<header class="rp-hero"><div class="wrap rp-hero-grid"><div>{kicker}{h1}{hook}<div class="rp-cta">{cta_btns}</div></div><div class="rp-meta"><span>Guide</span><b>{e(r["intent"])}</b><span>Cluster</span><b>{e(r["silo"])}</b></div></div></header>'
    elif arch == 'dossier':
        hero = f'<header class="rp-hero" {bg}><div class="rp-veil"></div><div class="wrap rp-hero-grid"><div>{kicker}{h1}{hook}<div class="rp-cta">{cta_btns}</div></div><aside class="rp-dossier"><p class="rp-kick">City dossier</p>{facts}</aside></div></header>'
    elif arch == 'sanctuary':
        hero = f'<header class="rp-hero"><div class="wrap rp-hero-grid"><div>{kicker}{h1}{hook}<div class="rp-cta">{cta_btns}</div></div><figure class="rp-arch" {bg}></figure></div></header>'
    else:  # portal
        hero = f'<header class="rp-hero"><div class="wrap"><div class="rp-console"><span>{e(r["silo"])}</span><span>No. {r["n"]:03d}</span></div>{h1}{hook}<div class="rp-cta">{cta_btns}</div></div></header>'

    # section blocks
    b_lead = f'<section class="rp-sec rp-lead"><div class="wrap rp-two"><div>{lead}</div>{pull}</div></section>'
    b_why = f'<section class="rp-sec rp-why tint"><div class="wrap rp-two"><div class="rp-why">{why}</div><div>{facts if arch != "dossier" else ""}{compare}</div></div></section>' if (c.get('facts') and arch != 'dossier') or compare else f'<section class="rp-sec rp-why tint"><div class="wrap rp-narrow">{why}</div></section>'
    b_steps = f'<section class="rp-sec rp-steps-sec" id="process"><div class="wrap"><p class="rp-kick">How it works</p><h2>Three commercial priorities</h2><ol class="rp-steps">{steps}</ol></div></section>'
    b_scope = f'<section class="rp-sec tint" id="scope"><div class="wrap rp-two"><div><p class="rp-kick">Scope matrix</p><h2>Principals &amp; engagement</h2><table class="rp-matrix"><tbody>{matrix}</tbody></table></div><div class="rp-check"><p class="rp-kick">{e(c.get("check_title", "Before you brief us"))}</p><ul>{checks}</ul></div></div></section>'
    deep = ''.join(f'<div><h3>{e(h)}</h3><p>{e(t)}</p></div>' for h, t in c['deep'])
    b_deep = f'<section class="rp-sec rp-deep"><div class="wrap"><p class="rp-kick">In depth</p><h2>What to know before you start</h2><div class="rp-deep-grid">{deep}</div></div></section>'
    b_faq = f'<section class="rp-sec" id="faq"><div class="wrap rp-narrow"><p class="rp-kick">Questions answered</p><h2>Frequently asked</h2><div class="rp-faq">{faq}</div></div></section>'
    b_links = f'<section class="rp-sec tint"><div class="wrap"><p class="rp-kick">Adjacent expertise</p><h2>Related in {e(r["silo"])}</h2><ul class="rp-links">{links}</ul></div></section>'
    order = [b_lead, b_why, b_steps, b_deep, b_scope, b_faq, b_links] if not flip else [b_lead, b_steps, b_why, b_deep, b_scope, b_faq, b_links]
    body = ''.join(order)
    if arch == 'playbook':
        toc = '<nav class="rp-toc" aria-label="On this page"><b>On this page</b><a href="#process">Process</a><a href="#scope">Scope &amp; checklist</a><a href="#faq">Questions</a></nav>'
        body = f'<div class="wrap rp-pb"><div>{toc}</div><div class="rp-pb-main">{body}</div></div>'
    if r['n'] == DIRECTORY_N:
        groups = {}
        for x in rows:
            if x['n'] != DIRECTORY_N:
                groups.setdefault(x['silo'], []).append(x)
        listing = ''.join(f'<div><h3>{e(s)}</h3><ul>' + ''.join(f'<li><a href="{href(x)}">{e(short(x))}</a></li>' for x in xs) + '</ul></div>' for s, xs in groups.items())
        body += f'<section class="rp-sec"><div class="wrap"><p class="rp-kick">Directory</p><h2>All representation services</h2><div class="rp-dir">{listing}</div></div></section>'
    cta = f'<section class="rp-cta-band" id="brief"><div class="wrap"><div><h2>Share your brief</h2><p>Tell Koonafa Global your product, target markets and timeline. We reply with a proposed scope.</p></div><a class="rp-btn" href="{mail}">Email Hello@koonafa.com</a></div></section>'
    nav = (f'<header class="mast"><div class="wrap mast-inner"><a class="brand" href="/global">KOONAFA<small>Hospitality Marketing &amp; Representation</small></a>'
           f'<nav class="primary-nav" aria-label="Primary"><a href="/global">Global</a><a href="/india">India</a><a href="{path(directory)}">Representation</a>'
           f'<a href="/reports-and-resources/">Reports &amp; Resources</a><a class="nav-contact" href="#brief">Contact</a></nav></div></header>')
    robots = 'noindex,follow' if r['n'] in OVERLAPS else 'index,follow,max-image-preview:large'
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(meta_title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Koonafa Global">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{HOST}{SOCIAL_IMAGE}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="{SOCIAL_ALT}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{HOST}{SOCIAL_IMAGE}">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="/india/fonts.css">
<link rel="stylesheet" href="/global/UAE/emirates.css">
<link rel="stylesheet" href="/global-footer.css">
<link rel="stylesheet" href="/global/representation/representation.css">
<script type="application/ld+json">{schema}</script>
</head>
<body class="rp rp-{arch}{' rp-flip' if flip else ''}" style="--accent:{accent}">
<a class="skip" href="#main-content">Skip to main content</a>
{nav}
<main id="main-content">
<nav class="rp-crumbs" aria-label="Breadcrumb"><ol class="wrap"><li><a href="/global">Global</a></li><li><a href="{path(directory)}">Representation</a></li><li>{e(r["silo"])}</li><li aria-current="page">{e(r["kw"])}</li></ol></nav>
<article>
{hero}
{body}
</article>
{cta}
</main>
{FOOTER}
</body>
</html>
'''


def build():
    rows = load()
    assert [r['n'] for r in rows] == list(range(1, 101))
    missing = [r['n'] for r in rows if r['n'] not in RC.CONTENT or 'deep' not in RC.CONTENT[r['n']]]
    if missing and '--partial' not in sys.argv:
        raise SystemExit(f'Missing content for pages: {missing}')
    done = [r for r in rows if r['n'] in RC.CONTENT]
    paths = [path(r) for r in rows]
    assert len(set(paths)) == 100 and len({r['kw'] for r in rows}) == 100
    for r in done:
        out = ROOT / path(r).strip('/') / 'index.html'
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(render(r, rows), encoding='utf-8')
    (ROOT / 'sitemap-representation.xml').write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + '\n'.join(f'  <url><loc>{HOST}{path(r)}</loc></url>' for r in rows if r['n'] not in OVERLAPS) + '\n</urlset>\n', encoding='utf-8')
    print(f'Built {len(done)}/100 pages')


if __name__ == '__main__':
    build()
