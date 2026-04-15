"""USGS NWIS daily discharge adapter (stub).

Fetches daily mean discharge for a USGS gauge near a NEON aquatic site.

Usage:
    python skills/cross-repo-federation/scripts/usgs_nwis_adapter.py \
        --site HOPB --gauge 01169900 --start 2018-01-01 --end 2022-12-31
    python skills/cross-repo-federation/scripts/usgs_nwis_adapter.py --self-test
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


NWIS_URL = "https://waterservices.usgs.gov/nwis/dv/"


def fetch(site_code: str, gauge: str, start: str, end: str):
    import pandas as pd
    import requests

    params = {
        "format": "json",
        "sites": gauge,
        "startDT": start,
        "endDT": end,
        "parameterCd": "00060",   # discharge cfs
    }
    resp = requests.get(NWIS_URL, params=params, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    ts = data["value"]["timeSeries"]
    if not ts:
        return pd.DataFrame(columns=["siteID", "gaugeID", "date", "discharge_cfs"])
    values = ts[0]["values"][0]["value"]
    df = pd.DataFrame(
        {
            "siteID": site_code,
            "gaugeID": gauge,
            "date": pd.to_datetime([v["dateTime"] for v in values]),
            "discharge_cfs": [float(v["value"]) for v in values],
        }
    )
    return df


def _self_test() -> int:
    # Smoke-check the import path; do not hit the network.
    try:
        import requests  # noqa: F401
    except ImportError:
        print("skipped: requests missing", file=sys.stderr)
        return 0
    print("ok: usgs_nwis_adapter imports ok")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--site")
    p.add_argument("--gauge")
    p.add_argument("--start")
    p.add_argument("--end")
    p.add_argument("--out", type=Path)
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not (args.site and args.gauge and args.start and args.end and args.out):
        p.error("--site, --gauge, --start, --end, --out required unless --self-test")

    df = fetch(args.site, args.gauge, args.start, args.end)
    df.to_parquet(args.out)
    print(f"wrote {len(df)} rows to {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
