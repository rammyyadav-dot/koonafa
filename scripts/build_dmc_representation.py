#!/usr/bin/env python3
"""Render the 100-page DMC / GSA representation architecture as static HTML.

Source: config/dmc-representation-100.txt (n@@silo@@keyword@@lsi@@intent@@volume@@competition@@title@@hook)
Output: /global/representation/<silo-slug>/<keyword-slug>/index.html + sitemap-representation.xml
"""
from html import escape
import json
import re
from urllib.parse import quote

from build_india import FOOTER, HOST, ROOT, SOCIAL_ALT, SOCIAL_IMAGE

BASE = '/global/representation'
DIRECTORY_N = 100
SOURCE = ROOT / 'config/dmc-representation-100.txt'
CSS = ROOT / 'global/representation/representation.css'


def slugify(text):
    return re.sub(r'-+', '-', re.sub(r'[^a-z0-9]+', '-', text.lower().replace('&', ' and '))).strip('-')


def load():
    rows = []
    for line in SOURCE.read_text(encoding='utf-8').splitlines():
        if not line.strip() or line.startswith('#'):
            continue
        n, silo, kw, lsi, intent, vol, comp, title, hook = line.split('@@')
        rows.append(dict(n=int(n), silo=silo, kw=kw, lsi=[x.strip() for x in lsi.split(',')],
                         intent=intent, vol=vol, comp=comp, title=title, hook=hook,
                         silo_slug=slugify(silo), slug=slugify(kw)))
    return rows


def market(row):
    text = (row['kw'] + ' ' + row['title']).lower()
    india = 'india' in text or any(k in text for k in ('delhi', 'mumbai', 'ahmedabad', 'bengaluru', 'kolkata', 'rajasthan', 'satte', 'otm'))
    uae = any(k in text for k in ('uae', 'dubai', 'abu dhabi', 'ras al khaimah', 'gcc', 'saudi', 'atm'))
    if india and uae or ('india' in text and 'uae' in text):
        return 'India & UAE'
    return 'India' if india else 'UAE & GCC' if uae else 'India & UAE'


def short_title(row):
    return re.sub(r'\s*\|\s*Koonafa.*$', '', row['title'])


def path(row):
    return f"{BASE}/{row['silo_slug']}/{row['slug']}/"


def siblings(row, rows):
    same = [r for r in rows if r['silo'] == row['silo'] and r['n'] != row['n']]
    same.sort(key=lambda r: ((r['n'] - row['n']) % 1000))  # next-in-silo first, wrapping
    return same[:4]


def faqs(row, mkt):
    t, kw = short_title(row), row['kw']
    lsi = ', '.join(row['lsi'])
    guide = row['intent'] == 'Informational'
    return [
        (f'What does Koonafa Global cover for {kw}?',
         f'{t} is handled as a defined commercial workstream: positioning, trade distribution and reporting. '
         f'Koonafa Global works with principals on {lsi}. Scope, territory and decision rights are agreed '
         f'in writing before any outreach begins, so both sides know what is covered.'),
        ('Which markets and buyers does this support?',
         f'This page focuses on {mkt}. Typical buyers include retail travel agents, wholesalers and consolidators, '
         'online travel agencies, MICE planners and corporate travel management companies. Koonafa Global confirms '
         'priority cities and buyer segments with each principal during onboarding rather than assuming coverage.'),
        ('How is the engagement structured and measured?' if not guide else 'How should a principal use this guidance?',
         'Engagements begin with a brief covering product, rates and target segments. Activity such as sales calls, '
         'roadshows, FAM trips and agent training is then planned against agreed priorities. Pipeline, quotation and '
         'account follow-up are reported on a regular schedule so the principal can judge progress against its own goals.'),
        ('What does a principal need to prepare before starting?',
         'Prepare a clear product description, current net or contract rates, availability and seasonality, '
         'cancellation terms and a named commercial contact. Add any target buyer lists, existing distribution '
         'partners and territories already assigned elsewhere, so Koonafa Global avoids duplicating accounts.'),
    ]


def render(row, rows):
    mkt, title, kw = market(row), short_title(row), row['kw']
    url = HOST + path(row)
    desc = row['hook'] if len(row['hook']) <= 155 else row['hook'][:152].rsplit(' ', 1)[0] + '…'
    meta_title = row['title'] if len(row['title']) <= 60 else title
    enquiry = 'mailto:Hello@koonafa.com?subject=' + quote(title + ' enquiry')
    sibs = siblings(row, rows)
    directory = next(r for r in rows if r['n'] == DIRECTORY_N)
    qa = faqs(row, mkt)
    org = HOST + '/global#organization'
    schema = json.dumps({'@context': 'https://schema.org', '@graph': [
        {'@type': 'Organization', '@id': org, 'name': 'Koonafa Global', 'url': HOST + '/global'},
        {'@type': 'Service', 'name': title, 'url': url, 'description': desc, 'provider': {'@id': org},
         'serviceType': row['silo'], 'areaServed': mkt.replace(' & ', ', ')},
        {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i, 'name': name, 'item': HOST + href}
            for i, (name, href) in enumerate([('Global', '/global'), ('Representation Services', path(directory)),
                                              (row['silo'], path(next(r for r in rows if r['silo'] == row['silo']))),
                                              (title, path(row))], 1)]},
        {'@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in qa]},
    ]}, ensure_ascii=False).replace('<', '\\u003c')
    e = escape
    lsi_text = ', '.join(row['lsi'])
    guide = row['intent'] == 'Informational'
    lead_in = ('Principals researching this topic usually want a practical answer before they brief an agency.'
               if guide else 'Principals appointing representation usually want clear coverage, accountable reporting and no duplicated accounts.')
    steps = (
        ('Define the Proposition', 'Positioning, rate-sheet or API readiness and buyer segmentation, agreed in a written brief.'),
        ('Activate Trade Distribution', 'Direct B2B sales calls, roadshows, FAM trips and agent training across Delhi NCR, Mumbai, Bengaluru, Ahmedabad, Dubai and Abu Dhabi, as the brief requires.'),
        ('Measure &amp; Scale Pipeline', 'RFP tracking, conversion reporting and account-level follow-up so the principal sees what is working.'),
    )
    step_html = ''.join(
        f'<li class="rep-step"><span class="rep-num">0{i}</span><p class="rep-kicker">Commercial priority</p>'
        f'<h3>{h}</h3><p>{p}</p></li>' for i, (h, p) in enumerate(steps, 1))
    faq_html = ''.join(f'<details class="rep-faq-item"><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in qa)
    link_html = ''.join(f'<li><a href="{path(r)}">{e(short_title(r))} <span aria-hidden="true">↗</span></a></li>' for r in sibs)
    return f'''<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(meta_title)}</title>
<meta name="description" content="{e(desc)}">
<meta name="robots" content="index,follow,max-image-preview:large">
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
<link rel="stylesheet" href="/india/india.css">
<link rel="stylesheet" href="/global-footer.css">
<link rel="stylesheet" href="/global/representation/representation.css">
<script type="application/ld+json">{schema}</script>
</head>
<body class="india-page rep-page">
<a class="skip" href="#main-content">Skip to main content</a>
<header class="mast"><div class="wrap mast-inner">
<a class="brand" href="/global">KOONAFA<small>Hospitality Marketing &amp; Representation</small></a>
<nav class="primary-nav" aria-label="Primary"><a href="/global">Global</a><a href="/india">India</a><a href="{path(directory)}">Representation Services</a><a href="/reports-and-resources/">Reports &amp; Resources</a><a class="nav-contact" href="#brief-form">Contact</a></nav>
</div></header>
<main id="main-content">
<nav class="india-breadcrumbs" aria-label="Breadcrumb"><ol class="wrap">
<li><a href="/global">Global</a></li><li>{e(mkt)}</li><li>{e(row['silo'])}</li><li aria-current="page">{e(kw)}</li>
</ol></nav>
<article>
<section class="hero india-topic-hero" aria-labelledby="page-title"><div class="wrap hero-body">
<p class="eyebrow">Koonafa Global · {e(row['silo'])}</p>
<h1 id="page-title">{e(title)}</h1>
<p class="hero-lead">{e(row['hook'])}</p>
<div class="btns"><a class="btn btn-gold" href="#brief-form">Appoint Your Representation Partner ↗</a><a class="rep-ghost" href="#scope">Explore Commercial Scope ↓</a></div>
</div></section>
<section class="section"><div class="wrap two-col">
<div><p class="rep-kicker">01 · The commercial opportunity</p><h2 class="heading">Why this <em>matters now.</em></h2></div>
<div><p>{lead_in} India and the UAE are two of the busiest travel-trade corridors in the region, and each rewards suppliers who are present, quotable and easy to contract.</p>
<p>{e(title)} sits within Koonafa Global’s {e(row['silo'].lower())} work for {e(mkt)}. Related buyer searches include {e(lsi_text)}; this page addresses {e(kw)} specifically, with sibling pages covering adjacent needs.</p></div>
</div></section>
<section class="section cream"><div class="wrap">
<p class="rep-kicker">02 · How representation works</p><h2 class="heading">Three workstreams, <em>one accountable team.</em></h2>
<ol class="rep-steps">{step_html}</ol>
</div></section>
<section class="section" id="scope"><div class="wrap">
<p class="rep-kicker">03 · Principals &amp; scope</p><h2 class="heading">Scope <em>matrix.</em></h2>
<table class="rep-matrix"><tbody>
<tr><th scope="row">Ideal principal</th><td>Organisations seeking this service for {e(mkt)} without building a local team first.</td></tr>
<tr><th scope="row">Target buyers</th><td>Retail agents, consolidators, OTAs, MICE planners and corporate travel management companies.</td></tr>
<tr><th scope="row">Focus topics</th><td>{e(lsi_text)}</td></tr>
<tr><th scope="row">Engagement model</th><td>Retainer, performance-linked or hybrid; agreed in writing with territory and KPIs.</td></tr>
</tbody></table>
</div></section>
<section class="section cream"><div class="wrap">
<p class="rep-kicker">04 · Questions answered</p><h2 class="heading">Frequently <em>asked.</em></h2>
<div class="rep-faq">{faq_html}</div>
</div></section>
<section class="section"><div class="wrap">
<p class="rep-kicker">05 · Adjacent expertise</p><h2 class="heading">Related <em>{e(row['silo'])}.</em></h2>
<ul class="rep-links">{link_html}<li><a href="{path(directory)}">All representation services <span aria-hidden="true">↗</span></a></li></ul>
</div></section>
</article>
<section class="callout" id="brief-form"><div class="wrap callout-inner">
<div><h2>Share your <em>brief.</em></h2><p>Tell Koonafa Global your product, target markets and timeline.</p></div>
<a class="btn" href="{enquiry}">Email Hello@koonafa.com</a></div></section>
</main>
{FOOTER}
</body>
</html>
'''


def render_directory(row, rows):
    """Page 100 doubles as the all-services directory so every page is linked from one hub."""
    html = render(row, rows)
    groups = {}
    for r in rows:
        if r['n'] != DIRECTORY_N:
            groups.setdefault(r['silo'], []).append(r)
    listing = ''.join(
        f'<div class="rep-dir-group"><h3>{escape(s)}</h3><ul>'
        + ''.join(f'<li><a href="{path(r)}">{escape(short_title(r))}</a></li>' for r in rs) + '</ul></div>'
        for s, rs in groups.items())
    block = f'<section class="section"><div class="wrap"><p class="rep-kicker">Directory</p><h2 class="heading">All <em>representation services.</em></h2><div class="rep-dir">{listing}</div></div></section>\n'
    return html.replace('</article>', block + '</article>', 1)


def build():
    rows = load()
    assert len(rows) == 100 and [r['n'] for r in rows] == list(range(1, 101)), 'expected rows 1..100'
    paths = [path(r) for r in rows]
    assert len(paths) == len(set(paths)), 'duplicate route'
    assert len({r['kw'] for r in rows}) == 100, 'duplicate primary keyword'
    for r in rows:
        out = ROOT / path(r).strip('/') / 'index.html'
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text((render_directory if r['n'] == DIRECTORY_N else render)(r, rows), encoding='utf-8')
    entries = '\n'.join(f'  <url><loc>{HOST}{p}</loc></url>' for p in paths)
    (ROOT / 'sitemap-representation.xml').write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + entries + '\n</urlset>\n', encoding='utf-8')
    print(f'Built {len(rows)} pages under {BASE}/')


if __name__ == '__main__':
    build()
