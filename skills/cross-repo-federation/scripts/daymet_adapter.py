"""Daymet v4 adapter.

Fetches daily precipitation, tmin, and tmax for a NEON site from ORNL DAAC's
Daymet single-pixel web service. Returns a pandas DataFrame shaped as:

    columns = [siteID, date, lat, lon, precip_mm, tmin_c, tmax_c]

The live path calls ``https://daymet.ornl.gov/single-pixel/api/data``.
The ``--self-test`` path synthesizes one year of data with known sums so
the spatiotemporal-join-planner tests are deterministic.

Usage:
    python skills/cross-repo-federation/scripts/daymet_adapter.py \
        --site HARV --lat 42.5369 --lon -72.1727 --start 2018 --end 2022
    python skills/cross-repo-federation/scripts/daymet_adapter.py --self-test
"""

from __future__ import annotations

import argparse
import io
import sys
from pathlib import Path


DAYMET_URL = "https://daymet.ornl.gov/single-pixel/api/data"


def fetch(site: str, lat: float, lon: float, year_start: int, year_end: int):
    import pandas as pd
    import requests

    params = {
        "lat": lat,
        "lon": lon,
        "vars": "prcp,tmin,tmax",
        "start": f"{year_start}-01-01",
        "end": f"{year_end}-12-31",
        "format": "csv",
    }
    resp = requests.get(DAYMET_URL, params=params, timeout=60)
    resp.raise_for_status()
    text = resp.text
    # Daymet CSV responses prepend header metadata lines starting with a space.
    # Find the real header line.
    lines = text.splitlines()
    header_idx = next(i for i, line in enumerate(lines) if line.startswith("year,yday"))
    body = "\n".join(lines[header_idx:])
    df = pd.read_csv(io.StringIO(body))
    df["date"] = pd.to_datetime(df["year"].astype(str) + df["yday"].astype(str).str.zfill(3), format="%Y%j")
    return pd.DataFrame(
        {
            "siteID": site,
            "date": df["date"],
            "lat": lat,
            "lon": lon,
            "precip_mm": df["prcp (mm/day)"],
            "tmin_c": df["tmin (deg c)"],
            "tmax_c": df["tmax (deg c)"],
        }
    )


def synth(site: str = "HARV", lat: float = 42.5369, lon: float = -72.1727, year_start: int = 2018, year_end: int = 2022):
    """Deterministic synthetic Daymet stream for tests and dry runs."""
    import pandas as pd

    idx = pd.date_range(f"{year_start}-01-01", f"{year_end}-12-31", freq="D")
    return pd.DataFrame(
        {
            "siteID": site,
            "date": idx,
            "lat": lat,
            "lon": lon,
            "precip_mm": 1.0,          # 1 mm/day everywhere → 30 mm per 30-day window
            "tmin_c": 5.0,
            "tmax_c": 20.0,
        }
    )


def _self_test() -> int:
    df = synth()
    assert len(df) == 5 * 365 + 1   # one leap day (2020)
    assert all(df["precip_mm"] == 1.0)
    print("ok: daymet_adapter synth stream correct")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--site")
    p.add_argument("--lat", type=float)
    p.add_argument("--lon", type=float)
    p.add_argument("--start", type=int)
    p.add_argument("--end", type=int)
    p.add_argument("--synth", action="store_true", help="emit deterministic synthetic data instead of live")
    p.add_argument("--out", type=Path)
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not (args.site and args.start and args.end and args.out):
        p.error("--site, --start, --end, --out are required unless --self-test")

    if args.synth:
        df = synth(args.site, args.lat or 0.0, args.lon or 0.0, args.start, args.end)
    else:
        if args.lat is None or args.lon is None:
            p.error("--lat and --lon are required for live fetch")
        df = fetch(args.site, args.lat, args.lon, args.start, args.end)

    df.to_parquet(args.out)
    print(f"wrote {len(df)} rows to {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
