# Data provenance and licences

Two datasets live here, and they are not interchangeable. One is a measured
station snapshot; the other is a modelled reanalysis series.

## 1. CPCB station snapshot — measured

| | |
| --- | --- |
| File | `raw/chennai_cpcb_2026-11-28T10.json` |
| Publisher | Central Pollution Control Board, via the Open Government Data platform |
| Endpoint | `https://api.data.gov.in/resource/3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69` |
| Filter | `filters[city]=Chennai` |
| Retrieved | 28 November 2026 |
| Coverage | 45 station-pollutant pairs, 7 stations, one timestamp (`28-11-2026 10:00:00`) |
| Personal data | None — station coordinates and pollutant values only |

**Licence: Government Open Data Licence – India (GODL-India).**
The licence grants a worldwide, royalty-free, non-exclusive right to use, adapt and
publish the data, including in adapted or derivative form, for commercial and
non-commercial purposes. In exchange, the user must publish an attribution
statement naming **the provider, the source and the licence**, including the URL of
the data. Non-endorsement also applies: nothing here suggests CPCB endorses this
analysis.

Attribution statement used by this repository:

> Data source: Central Pollution Control Board (CPCB), continuous ambient air
> quality monitoring, city of Chennai, snapshot 28-11-2026 10:00:00. Retrieved
> 28 November 2026 from the Open Government Data platform,
> https://api.data.gov.in/resource/3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69.
> Licensed under the Government Open Data Licence – India (GODL-India).

Keeping the raw response in a public repository is therefore permitted, provided
the statement above stays with it. It does, in this file, in the notebook and in
the top-level README. If CPCB later revises the resource, this file is a dated
snapshot rather than a live mirror — the fetch script is what reproduces a current
pull.

## 2. CAMS / Open-Meteo series — modelled

| | |
| --- | --- |
| File | `raw/cams_chennai_hourly_2026-08-31_2026-11-28.json` |
| Publisher | Open-Meteo, serving CAMS atmospheric composition products |
| Endpoint | `https://air-quality-api.open-meteo.com/v1/air-quality` |
| Point | 13.0827 N, 80.2707 E (central Chennai) |
| Coverage | 2,160 hourly rows, 31 Aug – 28 Nov 2026, no gaps |
| Personal data | None |

**Licence: CC BY 4.0.** Redistribution and adaptation are permitted with credit, a
link to the licence, and an indication of changes.

Attribution:

> Air quality data by [Open-Meteo.com](https://open-meteo.com/), containing
> modified Copernicus Atmosphere Monitoring Service (CAMS) information, licensed
> under CC BY 4.0. Retrieved 28 November 2026.

Changes made: columns renamed to short pollutant codes, and values aggregated to
daily and hourly summaries inside the analysis. The raw file is otherwise as
returned.

**Scope note:** Open-Meteo's free API tier is intended for non-commercial use. This
repository is an unfunded portfolio analysis; a commercial deployment would need
their paid tier and a review of the CAMS terms.

## 3. What is deliberately not here

- No scraped content, no news articles, no figures copied from reports.
- No personal data of any kind — no names, phone numbers or addresses.
- No API keys. Both fetch scripts run without one (CPCB needs a key; the committed
  snapshot means the analysis reproduces without it).

## 4. How to reproduce

```bash
python scripts/fetch_cpcb.py      # needs CPCB_API_KEY; writes a dated snapshot
python scripts/fetch_history.py   # no key required
python scripts/clean.py
```
