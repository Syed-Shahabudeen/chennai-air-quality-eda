"""Clean the CPCB Chennai snapshot into a tidy table.

Input : data/raw/chennai_cpcb_2026-11-28T10.json   (as returned by the API)
Output: data/clean/chennai_air_quality_clean.csv
        data/clean/station_pollutant_matrix.csv

CPCB returns one row per station-pollutant pair and uses the string "NA" for a
missing reading, so every value column has to be coerced before it is used. The
snapshot is a single hourly cross-section, not a time series.

Run:  python scripts/clean.py
"""

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "chennai_cpcb_2026-11-28T10.json"
CLEAN_DIR = ROOT / "data" / "clean"

VALUE_COLS = ["min_value", "max_value", "avg_value"]

# CPCB reports CO in mg/m3 and everything else in ug/m3. Keeping the unit next to
# the value prevents the classic mistake of comparing CO with PM2.5 numerically.
UNITS = {
    "CO": "mg/m3",
    "NH3": "ug/m3",
    "NO2": "ug/m3",
    "OZONE": "ug/m3",
    "PM10": "ug/m3",
    "PM2.5": "ug/m3",
    "SO2": "ug/m3",
}


def load_raw() -> pd.DataFrame:
    df = pd.read_json(RAW)
    df["station"] = df["station"].str.replace(r", Chennai - TNPCB$", "", regex=True)
    return df


def tidy(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    for col in VALUE_COLS:
        out[col] = pd.to_numeric(out[col], errors="coerce")

    out["unit"] = out["pollutant_id"].map(UNITS)
    out["reading_ts"] = pd.to_datetime(out["last_update"], format="%d-%m-%Y %H:%M:%S")

    out = out.rename(
        columns={
            "pollutant_id": "pollutant",
            "avg_value": "value",
            "min_value": "value_min",
            "max_value": "value_max",
        }
    )
    return out[
        [
            "city",
            "station",
            "latitude",
            "longitude",
            "reading_ts",
            "pollutant",
            "unit",
            "value",
            "value_min",
            "value_max",
        ]
    ].sort_values(["station", "pollutant"])


def main() -> None:
    CLEAN_DIR.mkdir(parents=True, exist_ok=True)

    raw = load_raw()
    clean = tidy(raw)
    clean.to_csv(CLEAN_DIR / "chennai_air_quality_clean.csv", index=False)

    matrix = (
        clean.pivot_table(index="station", columns="pollutant", values="value", aggfunc="first")
        .reindex(columns=["PM2.5", "PM10", "NO2", "SO2", "CO", "OZONE", "NH3"])
    )
    matrix.to_csv(CLEAN_DIR / "station_pollutant_matrix.csv")

    print(f"raw rows           : {len(raw)}")
    print(f"clean rows         : {len(clean)}")
    print(f"missing values (NA): {int(raw['avg_value'].astype(str).eq('NA').sum())}")
    print(f"stations           : {clean['station'].nunique()}")
    print(f"pollutants         : {clean['pollutant'].nunique()}")
    print(f"timestamps         : {clean['reading_ts'].nunique()}")
    print(f"matrix shape       : {matrix.shape}")


if __name__ == "__main__":
    main()
