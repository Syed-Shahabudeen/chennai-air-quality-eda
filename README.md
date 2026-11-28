# Chennai air quality — two honest datasets, and what each one supports

A data-analysis project about the thing most air-quality dashboards skip: **what the
data can actually support**. It pairs a measured one-hour CPCB snapshot with a
90-day modelled series, analyses each for what it can answer, and refuses the
questions neither can.

> **Two datasets, two labels, no blending.** The CPCB snapshot is *measured* and
> thin. The CAMS/Open-Meteo series is *modelled* and long. They are analysed
> separately because averaging them together would produce a number that is neither.

![Daily PM2.5, 90 days](analysis/figures/daily_pm25_90d.png)

## The headline numbers

| Question | Answer | From |
| --- | --- | --- |
| How often is the WHO 24-hour PM2.5 guideline exceeded? | **63 of 90 days (70%)** | 90-day series |
| How much worse is November than October? | **+55%** (19.8 → 30.6 µg/m³ monthly means) | 90-day series |
| How big is the day-to-day spread? | Daily means from **3.7 to 69.9 µg/m³** | 90-day series |
| Is there a rush-hour peak? | **Shallow** — 18:00 peak, 05:00 trough, ~19% amplitude | 90-day series |
| Are weekends cleaner? | **No** — 23.5 vs 23.4 µg/m³ | 90-day series |
| Which station reports the highest measured PM2.5? | **Velachery Res. Area, 57 µg/m³** | CPCB snapshot |
| How complete is the CPCB grid? | **41 of 49 station-pollutant cells** | CPCB snapshot |

## Part 1 — measured: one hour of the CPCB network

**Source:** CPCB via [data.gov.in](https://api.data.gov.in/resource/3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69),
`filters[city]=Chennai`, snapshot `28-11-2026 10:00:00`, 45 station-pollutant rows
across 7 stations and 7 pollutants, one timestamp.

![PM2.5 by station](analysis/figures/pm25_by_station.png)

**Findings** (every number computed in `analysis/chennai_air_quality_eda.ipynb`):

1. **The grid is incomplete and unevenly so.** 41 of 49 cells are filled: 4 are
   `NA` strings, 4 were never returned. PM2.5, NO2 and NH3 are complete; PM10, SO2,
   CO and ozone are each missing at two stations. Any city average is therefore
   computed over a different station set per pollutant.
2. **Velachery Res. Area reports the highest PM2.5 (57 µg/m³) and CO (50).**
   Perungudi reports the lowest PM2.5 at 31. The spread across one city in one hour
   is 26 µg/m³.
3. **Every reporting station is above the WHO 24-hour PM2.5 guideline of
   15 µg/m³** (range 31–57). An hourly reading is not a daily average, so this is a
   description of one hour, **not** an exceedance determination.
4. **Manali (CPCB) has the highest PM10 (84); Manali Village the highest NO2 (22),
   SO2 (11) and ozone (158).** Two stations ~4 km apart disagreeing on ozone by a
   factor of twenty is the most suspicious number in the snapshot.
5. **CO as published is unusable without a unit check.** Values of 24–50 are
   implausible as mg/m³; the modelled series, published in µg/m³, shows typical CO
   around 307 µg/m³, which supports the suspicion that CPCB's field is µg/m³ or
   rescaled. CO is excluded from comparison until the unit is confirmed.

**What one hour cannot do:** no diurnal cycle, no weekday effect, no trend, no
seasonal statement. That is why Part 2 exists.

## Part 2 — modelled: 90 days, 2,160 hours

**Source:** [Open-Meteo Air Quality API](https://open-meteo.com/en/docs/air-quality-api)
serving **CAMS** data at 13.0827 N, 80.2707 E, hourly, 31 Aug – 28 Nov 2026, no
gaps. This is **reanalysis, not a measurement** — it is not a station, and it is
not calibrated against one here.

![Diurnal profile](analysis/figures/diurnal_profile.png)

**Findings** (computed in `analysis/chennai_90_day_series.ipynb`):

1. **70% of days exceed the WHO 24-hour PM2.5 guideline.** 63 of 90 daily means are
   above 15 µg/m³, 32 above 25. Period mean 23.4, cleanest day 3.7, worst day 69.9
   (19 November).
2. **November is materially worse than the two months before it** — monthly means
   20.9 (Sep), 19.8 (Oct), 30.6 (Nov): a 55% rise into November. Consistent with
   the onset of the northeast monsoon, but this dataset cannot attribute a cause.
3. **The day is shallowly structured, not sharply bimodal.** Mean profile peaks at
   18:00 (25.5) and bottoms at 05:00 (21.4) — only ~19% of the daily mean — with a
   wide interquartile band at every hour.
4. **Weekends are indistinguishable from weekdays** (23.5 vs 23.4, +0.4%), which
   argues against commuting being the dominant driver in this series.
5. **PM2.5 dominates the particulate load:** PM2.5/PM10 averages 0.79, so most mass
   is in the fine fraction that carries the health burden.
6. **PM2.5 and PM10 move together (r = 0.98); ozone and NO2 only weakly oppose
   (r = −0.28)** — the direction photochemistry predicts, but not evidence of a
   titration regime at this resolution.

**What 90 modelled days cannot do:** resolve a street, stand in for a monitor, or
support an annual or multi-season claim. September–November is one season.

## Why both

| | CPCB snapshot | CAMS series |
| --- | --- | --- |
| Real measurements | **Yes** | No — reanalysis |
| Spatial detail | 7 named stations | one grid point |
| Time depth | 1 hour | 2,160 hours |
| Supports | cross-station comparison, data gaps, unit checks | daily means, diurnal shape, month-to-month change |
| Cannot support | anything temporal | anything about a specific station |

The professional habit being demonstrated is choosing the dataset that fits the
question, and saying which one a number came from.

## Repository layout

```
data/raw/       both source responses, committed as received (see data/README.md)
data/clean/     tidy long table + station x pollutant matrix
scripts/        fetch_cpcb.py, fetch_history.py, clean.py
analysis/       two executed notebooks + figures
```

## Run it

```bash
python -m venv .venv
.venv\Scripts\activate            # Windows;  source .venv/bin/activate elsewhere
pip install -r requirements.txt

python scripts/clean.py
jupyter lab analysis/
```

## Data licences and attribution

Full statements in **[data/README.md](data/README.md)**.

- CPCB data: **GODL-India** — redistribution permitted with provider, source and
  licence attributed; the attribution statement is published in `data/README.md`.
- Open-Meteo/CAMS data: **CC BY 4.0**, with the required credit and a note that
  columns were renamed and aggregated. Their free tier is non-commercial.

## Limitations, stated plainly

- One hour of station data is thin; that is a limitation of the public feed, not a
  choice, and the notebook says so rather than padding it.
- The 90-day series is modelled and unvalidated against Chennai monitors here. It
  supports statements about shape and spread, not about actual concentrations at an
  address.
- No meteorology (wind, mixing height, rainfall) is included, so November's rise is
  described, not explained.
- No AQI is computed. Doing so from a partial grid with an unverified CO unit would
  be invention.

## Next step that would change the conclusion

Co-locate a low-cost sensor with a CPCB monitor for two weeks and fit a calibration
curve. That single step is what would let this repository say something about
*measured* concentrations over time instead of modelling them.

## Licence

MIT (code). Data remains under the licences above.
