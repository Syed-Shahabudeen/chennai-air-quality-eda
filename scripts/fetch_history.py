"""Fetch a 90-day hourly air-quality series for central Chennai.

Source: Open-Meteo Air Quality API (https://open-meteo.com/en/docs/air-quality-api),
which serves the CAMS European/global atmospheric composition products.

IMPORTANT: this is **modelled reanalysis**, not a measurement. It is not a CPCB
station and must never be described as one. It is used here because it is the only
multi-week series obtainable without an API key, and because the questions in this
repository (diurnal shape, day-to-day spread) need a time series, which the CPCB
snapshot cannot provide.

Licence: Open-Meteo data is CC BY 4.0; underlying CAMS data requires attribution to
the Copernicus Atmosphere Monitoring Service. See data/README.md.

Usage:
    python scripts/fetch_history.py [--days 90]
"""

from __future__ import annotations

import argparse
import json
import urllib.parse
import urllib.request
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"

LAT, LON = 13.0827, 80.2707  # central Chennai (Anna Salai area)
VARIABLES = "pm2_5,pm10,nitrogen_dioxide,sulphur_dioxide,carbon_monoxide,ozone"


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--days", type=int, default=90)
    args = parser.parse_args()

    end = date(2026, 11, 28)
    start = end - timedelta(days=args.days - 1)

    query = urllib.parse.urlencode(
        {
            "latitude": LAT,
            "longitude": LON,
            "hourly": VARIABLES,
            "start_date": start.isoformat(),
            "end_date": end.isoformat(),
            "timezone": "Asia/Kolkata",
        }
    )
    url = f"https://air-quality-api.open-meteo.com/v1/air-quality?{query}"
    print(f"GET {url}")

    with urllib.request.urlopen(url, timeout=120) as response:
        payload = json.load(response)

    hours = len(payload.get("hourly", {}).get("time", []))
    print(f"hours returned: {hours}")

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    out = RAW_DIR / f"cams_chennai_hourly_{start.isoformat()}_{end.isoformat()}.json"
    out.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"written to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
