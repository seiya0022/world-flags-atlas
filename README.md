# Flags & Nations Atlas

A study tool for learning the countries of the world on numbered regional maps. For each country it shows the name, flag, capital, the story behind the flag and a memory tip. It covers 197 countries (plus French Guiana) in 14 regions, switches between English and Japanese, and has a map quiz and a shape quiz.

Live site: https://world-flags-atlas.seiya0022.workers.dev/

The build produces a single HTML file that needs no other files of its own: the map data and flags are embedded, and d3 and topojson-client are loaded from a CDN.

## Layout

```
data/
  countries.json           Per-country data, one entry per country, with ja/en side by side
  regions.json             Region names, map extent, member countries and their numbering
  translations.lock.json   Which Japanese text each English field was translated from (generated)
src/template.html          The page itself (HTML/CSS/JS)
public/                    Files copied as-is into dist/ (share image og.png, Cloudflare _headers)
tools/make_og.py           Generates the share-image source tools/og.svg
vendor/                    Map data (world-atlas, Natural Earth lakes) and flag SVGs (flag-icons)
build.py                   Checks the data and builds dist/index.html
wrangler.jsonc             Cloudflare Workers config (publishes dist/)
```

## Build

```bash
python3 build.py
```

The output is `dist/index.html` (not tracked by git). It needs only Python 3, with no extra packages.

The contents of `public/` (the share image `og.png` and Cloudflare's `_headers`) are copied into `dist/` unchanged.

## Publishing (Cloudflare Workers)

The GitHub repository is connected to Cloudflare, so every push to `main` builds and publishes the site. The folder to publish (`dist`) is set in `wrangler.jsonc`. In the Worker's settings (Settings → Build):

| Setting | Value |
|---|---|
| Build command | `python3 build.py --strict` |
| Deploy command | `npx wrangler deploy` |

The Worker's name must match `name` in `wrangler.jsonc` (`world-flags-atlas`).

The public URL is set as `SITE_URL` in `build.py`. It is used for the share-card (Open Graph) tags and to load Cloudflare Web Analytics only on the published site. If the site moves to its own domain, change it there (the `SITE_URL` environment variable also overrides it). The Web Analytics token is `ANALYTICS_TOKEN` in `build.py`.

To remake the share image, run `python3 tools/make_og.py` to write `tools/og.svg`, render it in a browser as a 1200×630 PNG, and replace `public/og.png`.

## Editing the data

### Fixing a country's details

Edit the country in `data/countries.json`. Each field keeps the Japanese and English text next to each other.

```json
"td": {
  "id": "148",
  "name":    { "ja": "チャド", "en": "Chad" },
  "capital": { "ja": "ンジャメナ", "en": "N'Djamena" },
  "flag":    { "ja": "…", "en": "…" },
  "tip":     { "ja": "…", "en": "…" }
}
```

- `id` links the entry to the map data (ISO 3166-1 numeric code). Kosovo uses `XK`.
- `"territory": true` marks a place that is not a country (French Guiana). It appears in the lists and quizzes but is not counted in "N countries".
- `label_point` is where the number marker goes, as `[longitude, latitude]`. If omitted, the marker goes at the centre of the country's largest landmass.

### Moving a country to another region or renumbering

Edit only the `countries` array in `data/regions.json`. The order of the array is the numbering on the map.

### Checking translations

Japanese is the source language. When Japanese text changes, the build lists the English fields that should be reviewed:

```
English may be out of date (1): td.tip
```

After updating the English, record it:

```bash
python3 build.py --accept-translations
```

`python3 build.py --strict` stops with an error while any English text is out of date.

The build also checks that every country is in exactly one region, that every field has both ja and en text, and that every flag file exists.

## Borders and territories

Borders follow the position of the Japanese government. The source map data shows de facto control, so the page adjusts it at load time:

- Crimea is shown as part of Ukraine.
- The Northern Territories (Etorofu, Kunashiri, Shikotan, Habomai) are shown as part of Japan.
- Somaliland is shown as part of Somalia.
- French Guiana is split from France's outline and listed in South America as a territory.

## Sources and licenses

- Map: [world-atlas](https://github.com/topojson/world-atlas) 2.0.2 (Natural Earth 1:50m), ISC License — `vendor/world-atlas/LICENSE`
- Lakes: [Natural Earth](https://www.naturalearthdata.com/) 1:50m lakes 5.1.2, public domain — `vendor/natural-earth/README.md`
- Flags: [flag-icons](https://github.com/lipis/flag-icons) 7.2.3, MIT License — `vendor/flag-icons/LICENSE`
- The country notes were written by AI and have not been fact-checked one by one.
