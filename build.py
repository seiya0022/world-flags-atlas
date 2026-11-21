#!/usr/bin/env python3
"""Build dist/index.html from src/template.html, data/ and vendor/.

Usage:
  python3 build.py                        # check data, warn about stale English, build
  python3 build.py --strict               # same, but fail if any English text is stale
  python3 build.py --accept-translations  # record the current Japanese text as translated

Japanese is the source language. data/translations.lock.json stores a hash of the
Japanese text each English field was translated from; when the Japanese text changes,
the build lists the English fields that need re-translating.
"""
import argparse
import hashlib
import json
import os
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
TEXT_FIELDS = ("name", "capital", "flag", "tip")
LANGS = ("ja", "en")
SITE_URL = "https://world-flags-atlas.zy2gtm7mn8.workers.dev/"  # where the site is published
# Cloudflare Web Analytics (cookie-free page-view counts). The token is public by design.
ANALYTICS_TOKEN = "9e3c969009cf47f9895d6737476e9b9e"


def path(*p):
    return os.path.join(ROOT, *p)


def load(*p):
    with open(path(*p), encoding="utf-8") as f:
        return json.load(f)


def ja_hash(text):
    return hashlib.sha1(text.encode("utf-8")).hexdigest()[:10]


def validate(countries, regions):
    errors = []
    seen = {}
    for r in regions:
        for lang in LANGS:
            if not r["name"].get(lang):
                errors.append(f"region {r['key']}: missing name.{lang}")
        for iso in r["countries"]:
            if iso not in countries:
                errors.append(f"region {r['key']}: unknown country '{iso}'")
            if iso in seen:
                errors.append(f"country '{iso}' is in both {seen[iso]} and {r['key']}")
            seen[iso] = r["key"]
    for iso, c in countries.items():
        if iso not in seen:
            errors.append(f"country '{iso}' is not in any region")
        for field in TEXT_FIELDS:
            for lang in LANGS:
                if not c.get(field, {}).get(lang):
                    errors.append(f"{iso}: missing {field}.{lang}")
        if not os.path.exists(path("vendor", "flag-icons", "4x3", f"{iso}.svg")):
            errors.append(f"{iso}: no flag file vendor/flag-icons/4x3/{iso}.svg")
    ids = [c["id"] for c in countries.values()]
    for dup in {i for i in ids if ids.count(i) > 1}:
        errors.append(f"duplicate map id {dup}")
    return errors


def stale_translations(countries, lock):
    stale = []
    for iso, c in countries.items():
        for field in TEXT_FIELDS:
            if lock.get(iso, {}).get(field) != ja_hash(c[field]["ja"]):
                stale.append(f"{iso}.{field}")
    return stale


def social_tags(site_url, html):
    """Open Graph / Twitter card tags. They need absolute URLs, so they are only added
    when the site's public URL is known (--site-url or SITE_URL)."""
    if not site_url:
        return ""
    import html as h
    import re
    base = site_url.rstrip("/") + "/"
    title = h.unescape(re.search(r"<title>(.*?)</title>", html).group(1))
    desc = re.search(r'<meta name="description" content="(.*?)">', html).group(1)
    tags = {
        "og:type": "website", "og:url": base, "og:title": title, "og:description": desc,
        "og:image": base + "og.png", "og:image:width": "1200", "og:image:height": "630",
        "og:locale": "en_US", "og:locale:alternate": "ja_JP",
    }
    out = [f'<meta property="{k}" content="{h.escape(v)}">' for k, v in tags.items()]
    out.append('<meta name="twitter:card" content="summary_large_image">')
    out.append(f'<link rel="canonical" href="{h.escape(base)}">')
    return "\n".join(out)


def analytics_tag(site_url):
    """Cloudflare Web Analytics beacon, loaded only on the published host so that local
    previews and other copies of the page are not counted."""
    if not (site_url and ANALYTICS_TOKEN):
        return ""
    from urllib.parse import urlparse
    host = urlparse(site_url).hostname
    beacon = json.dumps({"token": ANALYTICS_TOKEN})
    return (
        "\n<script>if (location.hostname === " + json.dumps(host) + ") {"
        " const s = document.createElement(\"script\"); s.type = \"module\";"
        " s.src = \"https://static.cloudflareinsights.com/beacon.min.js\";"
        " s.dataset.cfBeacon = " + json.dumps(beacon) + "; document.head.appendChild(s); }</script>"
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--accept-translations", action="store_true")
    ap.add_argument("--out", default=path("dist", "index.html"))
    ap.add_argument("--site-url", default=os.environ.get("SITE_URL", SITE_URL),
                    help="public URL of the site, for share-card (OGP) tags; '' leaves them out "
                         "(default: env SITE_URL, else SITE_URL in build.py)")
    args = ap.parse_args()

    countries = load("data", "countries.json")
    regions = load("data", "regions.json")

    errors = validate(countries, regions)
    if errors:
        print("Data errors:\n  " + "\n  ".join(errors))
        sys.exit(1)

    lock_path = path("data", "translations.lock.json")
    if args.accept_translations:
        lock = {iso: {f: ja_hash(c[f]["ja"]) for f in TEXT_FIELDS} for iso, c in countries.items()}
        with open(lock_path, "w", encoding="utf-8") as f:
            json.dump(lock, f, ensure_ascii=False, indent=1, sort_keys=True)
            f.write("\n")
        print(f"Recorded translations for {len(lock)} countries.")
    lock = load("data", "translations.lock.json") if os.path.exists(lock_path) else {}
    stale = stale_translations(countries, lock)
    if stale:
        shown = ", ".join(stale[:20]) + (" …" if len(stale) > 20 else "")
        print(f"English may be out of date ({len(stale)}): {shown}")
        print("  Update the English text, then run: python3 build.py --accept-translations")
        if args.strict:
            sys.exit(1)

    flags = {}
    for iso in countries:
        with open(path("vendor", "flag-icons", "4x3", f"{iso}.svg"), encoding="utf-8") as f:
            flags[iso] = f.read().strip()
    topo = load("vendor", "world-atlas", "countries-50m.json")
    lakes = load("vendor", "natural-earth", "lakes-50m.json")
    licenses = []
    for name, rel in (("flag-icons", ("vendor", "flag-icons", "LICENSE")),
                      ("world-atlas", ("vendor", "world-atlas", "LICENSE"))):
        with open(path(*rel), encoding="utf-8") as f:
            licenses.append({"name": name, "text": f.read().strip()})

    def js(o):
        return json.dumps(o, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    with open(path("src", "template.html"), encoding="utf-8") as f:
        html = f.read()
    for placeholder, value in (
        ("/*__TOPO__*/null", topo),
        ("/*__LAKES__*/null", lakes),
        ("/*__FLAGS__*/{}", flags),
        ("/*__COUNTRIES__*/{}", countries),
        ("/*__REGIONS__*/[]", regions),
        ("/*__LICENSES__*/[]", licenses),
    ):
        if placeholder not in html:
            sys.exit(f"template is missing {placeholder}")
        html = html.replace(placeholder, js(value))

    html = html.replace("<!--__SOCIAL__-->", social_tags(args.site_url, html) + analytics_tag(args.site_url))

    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    # static files served next to the page (e.g. the share-card image og.png)
    import shutil
    public = path("public")
    if os.path.isdir(public):
        shutil.copytree(public, os.path.dirname(args.out), dirs_exist_ok=True)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(html)
    territories = sum(1 for c in countries.values() if c.get("territory"))
    print(f"Built {os.path.relpath(args.out, ROOT)}: {len(regions)} regions, "
          f"{len(countries) - territories} countries + {territories} territories, "
          f"{os.path.getsize(args.out) / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
