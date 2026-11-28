# Chennai air quality — a data analyst's first look at the CPCB network

An honest, small analysis of one hour of real CPCB monitoring data for Chennai,
built to answer a question a reviewer can check: *what does the public CPCB feed
actually contain, and what can and cannot be concluded from it?*

Everything numeric in this repository is computed from the 45 rows in
`data/raw/`. Nothing is estimated, filled, or borrowed from a news article.

![PM2.5 by station](analysis/figures/pm25_by_station.png)

## The data

| Field | Value |
| --- | --- |
| Source | CPCB via [data.gov.in](https://api.data.gov.in/resource/3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69), resource `3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69` |
| Filter | `filters[city]=Chennai` |
| Snapshot timestamp | `28-11-2026 10:00:00` |
| Fetched | 28 November 2026 |
| Rows | 45 station-pollutant pairs |
| Stations | 7 |
| Pollutants | PM2.5, PM10, NO2, SO2, CO, OZONE, NH3 |
| Distinct timestamps | **1** |

The raw response is committed unchanged at
`data/raw/chennai_cpcb_2026-11-28T10.json` so the analysis can be reproduced
without an API key.

## Method

1. `scripts/fetch_cpcb.py` — paginated pull from the CPCB resource. The API caps
   `limit` at 10, so the script walks offsets until the reported total is reached.
   It needs a key; the committed raw file means you do not need one to reproduce
   the analysis.
2. `scripts/clean.py` — coerce `min_value` / `max_value` / `avg_value` from strings
   to numbers (the API uses `"NA"`), attach a unit per pollutant, normalise station
   names, and pivot to a station × pollutant matrix.
3. `analysis/chennai_air_quality_eda.ipynb` — coverage, per-pollutant summary,
   three figures, findings. Executed end to end; outputs are stored in the
   notebook.

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows;  source .venv/bin/activate elsewhere
pip install -r requirements.txt

python scripts/clean.py
jupyter lab analysis/chennai_air_quality_eda.ipynb
```

## Findings

**1. The grid is incomplete, and unevenly so.**
41 of 49 station-pollutant cells have a value. The 8 empty cells come from 4 `NA`
strings plus 4 pairs the API never returned. PM2.5, NO2 and NH3 are complete across
all seven stations; PM10, SO2, CO and ozone are each missing at two. Any
"city average" is therefore computed over different station sets per pollutant —
a detail that quietly invalidates most comparisons built on this feed.

**2. Velachery Res. Area reports the highest PM2.5 and CO in this hour.**
PM2.5 = 57 µg/m³ and CO = 50 (units unverified, see finding 5). Perungudi reports
the lowest PM2.5 at 31 µg/m³. The spread across one city at one moment is
26 µg/m³.

**3. Every reporting station sits above the WHO 24-hour PM2.5 guideline of
15 µg/m³** (range 31-57). This is a single hourly reading compared with a 24-hour
benchmark: it is a description of one hour, **not** an exceedance determination.
An hourly value cannot establish a daily average, and this repository does not
claim one.

**4. Manali (CPCB) has the highest PM10 at 84 µg/m³; Manali Village the highest
NO2 (22), SO2 (11) and ozone (158).** The two Manali stations are roughly 4 km
apart, which makes their ozone disagreement (158 vs 8 in the same hour) the most
suspicious number in the snapshot.

**5. CO as published is not usable without a unit check.** Values of 24-50 are
implausible as mg/m³ for ambient Chennai and consistent with µg/m³ or a rescaled
field. CPCB documents CO in mg/m³ for some feeds. Until the unit is confirmed
against the source documentation, CO is excluded from comparison — the alternative
is a number that looks authoritative and is wrong.

**6. There is no trend here, and none is claimed.** One timestamp means no diurnal
cycle, no weekday effect, no seasonal statement.

## What is missing, and why it matters

| Gap | Consequence |
| --- | --- |
| One hour only | No temporal analysis at all |
| No station metadata (land use, height, instrument) | Inter-station differences cannot be attributed |
| No quality flags | `NA` and `0` have to be treated as missing and anomalous by judgement |
| No AQI computed | AQI needs a complete grid and a verified CO unit; computing it here would be invention |
| Historical series not included | CPCB supports date filters and OpenAQ v3 needs a key; the pipeline is written so a history can be dropped in |

## Repository layout

```
data/raw/       CPCB response, committed as received
data/clean/     tidy long table + station x pollutant matrix
scripts/        fetch and clean pipeline
analysis/       executed notebook + figures
```

## Reproducing

```bash
python scripts/clean.py                               # rebuilds data/clean
python -m nbconvert --execute analysis/*.ipynb        # re-runs the notebook
```

## Citation

Central Pollution Control Board, continuous ambient air quality monitoring data,
city of Chennai, snapshot `28-11-2026 10:00:00`, retrieved 28 November 2026 via
data.gov.in.

## Licence

MIT.
