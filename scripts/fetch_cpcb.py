"""Fetch the CPCB Chennai snapshot from data.gov.in.

The public resource caps `limit` at 10, so this walks offsets until it has the
reported total. A key is required by the API; put it in CPCB_API_KEY. Do not
commit the key.

Usage:
    export CPCB_API_KEY=...            # bash
    setx CPCB_API_KEY "..."            # Windows
    python scripts/fetch_cpcb.py

Writes data/raw/chennai_cpcb_<timestamp>.json
"""

from __future__ import annotations

import json
import os
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"

RESOURCE = "3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69"
ENDPOINT = f"https://api.data.gov.in/resource/{RESOURCE}"
PAGE_SIZE = 10  # the API silently caps larger limits


def fetch_page(api_key: str, offset: int) -> dict:
    query = urllib.parse.urlencode(
        {
            "api-key": api_key,
            "format": "json",
            "limit": PAGE_SIZE,
            "offset": offset,
            "filters[city]": "Chennai",
        }
    )
    with urllib.request.urlopen(f"{ENDPOINT}?{query}", timeout=60) as response:
        return json.load(response)


def main() -> int:
    api_key = os.environ.get("CPCB_API_KEY")
    if not api_key:
        print("CPCB_API_KEY is not set. See the module docstring.", file=sys.stderr)
        return 1

    first = fetch_page(api_key, 0)
    total = int(first.get("total", 0))
    records = list(first.get("records", []))
    print(f"total reported: {total}")

    offset = PAGE_SIZE
    while offset < total:
        page = fetch_page(api_key, offset)
        batch = page.get("records", [])
        if not batch:
            break
        records.extend(batch)
        print(f"  offset {offset:>3}: +{len(batch)} (have {len(records)})")
        offset += PAGE_SIZE
        time.sleep(0.4)  # be polite to a public API

    unique = {(r["station"], r["pollutant_id"], r["last_update"]): r for r in records}
    stamp = next(iter(unique.values()))["last_update"].replace(" ", "T").replace(":", "-")

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    out = RAW_DIR / f"chennai_cpcb_{stamp}.json"
    out.write_text(json.dumps(list(unique.values()), indent=2, ensure_ascii=False), encoding="utf-8")

    print(f"rows fetched {len(records)}, unique {len(unique)}")
    print(f"written to {out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
