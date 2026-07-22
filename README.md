# The Drone Show Cost Record

*A public-records dataset of outdoor drone light show contract prices —
assembled entirely from municipal council minutes, procurement records,
and reporting on public agreements.*

## What this is

"What does a drone show cost?" is one of the highest-volume buyer
questions in the aerial-effects space, currently answered nowhere with
primary sources. Every row is a real, publicly disclosed figure — a
council-approved contract, a procurement tender, or (clearly labeled) a
reported estimate — traceable to its source. Published by
[Sitara Skies](https://skies.sitara.systems/), an aerial show design
studio, as one of the R-track records alongside The Show-File
Compatibility Matrix, The Fleet Operator Directory, and The Indoor
Aerial Permitting Record.

See `docs/methodology.md` for full sourcing and per-drone computation
rules.

## Data

| File | Rows | Source |
|---|---|---|
| `data/contracts.csv` | 19 | Municipal council minutes/Legistar records, procurement tenders, and news reporting on public agreements (18 US rows + 1 UK tender, plus 1 market-study context row) |

Columns: `slug, date, buyer_event, location, fleet_size, amount_display,
currency, per_drone_display, amount_type, indoor_outdoor,
whats_included, vendor, source_url, source_type, accessed_date`.

## Known caveats

- Per-drone cost is computed (amount ÷ fleet size, rounded to the
  nearest $10) only where both figures are a clean, disclosed number for
  a single show — left blank for combined-scope contracts, partial
  grants, undisclosed fleet sizes, or a cost figure that moved across
  reports before settling.
- Two rows are non-USD (Shellharbour, Australia in AUD; Coventry, UK in
  GBP) — kept as non-US comparables, never mixed into USD figures.
- One row (Long Beach, "Big Bang on the Bay") is a reported organizer
  estimate, not a signed contract, and is labeled as such.
- One row (SPH Engineering market study) is an aggregate market
  statistic across ~1,000 shows in 62 countries, not an individual
  transaction — included for context only.
- This record covers outdoor drone light shows only; indoor operated
  aerial effects are priced differently and are not represented here.

## License

Dataset and documentation released under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Attribution:
"The Drone Show Cost Record."
