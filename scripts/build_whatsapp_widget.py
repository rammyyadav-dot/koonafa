"""Install one WhatsApp widget on each published, navigable HTML page."""

import re

LEGACY_PANEL = re.compile(r'(?:<!-- DMC WHATSAPP WIDGET START -->\s*)?<details\b[^>]*\bdata-dmc-wa(?=[\s=>])[^>]*>.*?</details>(?:\s*<!-- DMC WHATSAPP WIDGET END -->)?', re.I | re.S)
LEGACY_SCRIPT = re.compile(r'<script\b[^>]*\bsrc=["\']/global/representation/dmc-destinations/widget\.js["\'][^>]*>\s*</script>', re.I)
REFRESH = re.compile(r'<meta\b[^>]*\bhttp-equiv\s*=\s*["\']?refresh\b', re.I)
ASSETS = ('<link rel="stylesheet" href="/koonafa-whatsapp.css">\n'
          '<script defer src="/koonafa-whatsapp.js"></script>\n')


def install_widget(html):
    if REFRESH.search(html) or not re.search(r"<body\b", html, re.I) or "/koonafa-whatsapp.js" in html:
        return html
    html = LEGACY_PANEL.sub("", html)
    html = LEGACY_SCRIPT.sub("", html)
    return re.sub(r"</head\s*>", lambda m: ASSETS + m[0], html, count=1, flags=re.I)


def build_whatsapp(output):
    count = 0
    for path in output.rglob("*.html"):
        original = path.read_bytes()
        updated = install_widget(original.decode("utf-8")).encode("utf-8")
        if updated != original:
            path.write_bytes(updated)
            count += 1
    print(f"WhatsApp widget: {count} published pages")
