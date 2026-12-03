"""Insert the "Representation" tab into every site navigation (idempotent).

Run:  python3 scripts/add_reports_nav.py
Handles each navigation template used on the site, the shared footer quick links,
and nav.js. Safe to re-run: a nav that already links to /reports-and-resources/ is skipped.
"""
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
HREF = "/global/representation/corporate-and-partner-portal/koonafa-global-100-hospitality-and-travel-services/"
ABS = "https://www.koonafa.com" + HREF
LABEL = "Representation"
SKIP_DIRS = {".git", "reports-and-resources", "node_modules"}
GENERATED_OK = ("global", "representation")


def add_primary(m):
    block = m.group(0)
    if HREF in block:
        return block
    link = f'<a href="{HREF}">{LABEL}</a>'
    if '<a class="nav-contact"' in block:
        return block.replace('<a class="nav-contact"', link + '<a class="nav-contact"', 1)
    return block.replace("</nav>", link + "</nav>", 1)


def patch(path: Path, text: str) -> str:
    name = path.name
    # 1. generated Dubai / India / Abu Dhabi / GSA-index templates
    text = re.sub(r'<nav class="primary-nav"[^>]*>.*?</nav>', add_primary, text, flags=re.S)
    # 2. DMC / GSA / gsa/*.html header
    if re.search(r'<nav class="nav" id="nav"', text) and '<a class="nav-cta"' in text:
        m = re.search(r'<nav class="nav" id="nav".*?</nav>', text, flags=re.S)
        if m and HREF not in m.group(0):
            new = m.group(0).replace('<a class="nav-cta"', f'<a href="{HREF}">{LABEL}</a><a class="nav-cta"', 1)
            text = text.replace(m.group(0), new, 1)
    # 3. About page
    m = re.search(r'<nav id="nav" class="about-nav".*?</nav>', text, flags=re.S)
    if m and HREF not in m.group(0):
        new = m.group(0).replace('<a href="/global#contact">Contact</a>', f'<a href="{HREF}">{LABEL}</a><a href="/global#contact">Contact</a>', 1)
        text = text.replace(m.group(0), new, 1)
    # 4. Home page (desktop list + overlay menu)
    if path == ROOT / "index.html":
        if f'href="{ABS}">{LABEL}' not in text:
            text = text.replace('<li><a href="https://www.koonafa.com/global#contact">Contact</a></li>',
                                f'<li><a href="{ABS}">{LABEL}</a></li>\n    <li><a href="https://www.koonafa.com/global#contact">Contact</a></li>', 1)
            text = text.replace('<a class="mo-link" href="https://www.koonafa.com/global#contact">Contact</a>',
                                f'<a class="mo-link" href="{ABS}">{LABEL}</a>\n    <a class="mo-link" href="https://www.koonafa.com/global#contact">Contact</a>', 1)
    # 5. Global + hospitality landing pages
    if name in ("global.html", "GlobalHospitalitymarketing.html"):
        if f'<li><a href="{HREF}">' not in text:
            text = text.replace('<li><a href="#contact">Contact</a></li>',
                                f'<li><a href="{HREF}">{LABEL}</a></li>\n            <li><a href="#contact">Contact</a></li>', 1)
        if name == "global.html" and f'<a href="{HREF}" class="mobile-menu-link">' not in text:
            text = text.replace('<a href="#contact" class="mobile-menu-link">Contact</a>',
                                f'<a href="{HREF}" class="mobile-menu-link">{LABEL}</a>\n            <a href="#contact" class="mobile-menu-link">Contact</a>', 1)
    return text


def main():
    changed = 0
    for path in ROOT.rglob("*.html"):
        rel = path.relative_to(ROOT)
        if rel.parts[0] in SKIP_DIRS or rel.parts[:2] == GENERATED_OK:
            continue
        old = path.read_text(encoding="utf-8")
        new = patch(path, old)
        if new != old:
            path.write_text(new, encoding="utf-8")
            changed += 1
    # nav.js shared nav
    js = ROOT / "nav.js"
    s = js.read_text()
    if "global/representation" not in s:
        s = s.replace("    { label: 'News',", "    { label: 'Representation', href: '" + ABS + "' },\n    { label: 'News',", 1)
        js.write_text(s)
        changed += 1
    # shared footer template quick links
    tpl = ROOT / "components/global-footer.template"
    t = tpl.read_text()
    if HREF not in t:
        t = t.replace('<li><a href="/reports-and-resources/">Reports &amp; Resources</a></li>',
                      f'<li><a href="/reports-and-resources/">Reports &amp; Resources</a></li><li><a href="{HREF}">{LABEL}</a></li>', 1)
        tpl.write_text(t)
        changed += 1
    print(f"Updated {changed} files.")


if __name__ == "__main__":
    main()
