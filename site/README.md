# The Drone Show Cost Record — site

Static site framing the dataset one level up (`../data/contracts.csv`):
home page, a searchable/filterable browse table over all 19 rows, and a
rendered methodology page. Same content-fragment + YAML front matter ->
Jinja2 -> static-output pattern as `sitara-website/site/` and The Exhibit
Cost Record, tinted toward Sitara Skies' purple family.

`/browse/` renders every row as a real `<tr>` at build time — the full
dataset ships in the HTML, not fetched via a JS call after load — so
crawlers and no-JS visitors see the complete table. `filter.js` only
hides/shows rows client-side.

## Build

```
pip install -r requirements.txt
python build.py            # -> _site/
```

`build.py` calls `scripts/export_data.py`'s `build_substitutions()`,
which regenerates `assets/data/contracts.json` from
`../data/contracts.csv` every build (per-drone costs are computed once
in the data-generation step, not re-derived at build time from display
strings).

## Local preview

```
python -m http.server 8096 -d _site
```

## Deployment target

Designed to be folded into `sitara-skies-website`'s deploy pipeline as
`/records/drone-show-costs/`, the same way `experiential-design-index`
and `exhibit-cost-record` fold into `sitara-website`. `SITE_URL` defaults
to `https://skies.sitara.systems/records/drone-show-costs` (override via
the `SITE_URL` env var for a preview/interim deploy).

Until that fold-in lands, `.github/workflows/deploy-pages.yml` builds and
deploys this repo standalone to GitHub Pages at
`https://sitara-systems.github.io/drone-show-costs/` for preview.

## Status

Built, not yet folded into the parent site's deploy pipeline. Data
research completed 2026-07-22; content pages authored same day.
