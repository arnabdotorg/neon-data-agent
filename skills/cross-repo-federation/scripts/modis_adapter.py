"""MODIS NDVI via Google Earth Engine (scaffold).

Requires ``earthengine-api`` and a configured service account. Falls back
to a synthetic NDVI stream for dry runs and the self-test.

Usage:
    python skills/cross-repo-federation/scripts/modis_adapter.py \
        --site HARV --lat 42.5369 --lon -72.1727 --start 2018 --end 2022
    python skills/cross-repo-federation/scripts/modis_adapter.py --self-test
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def synth(site: str, lat: float, lon: float, year_start: int, year_end: int):
    import numpy as np
    import pandas as pd

    idx = pd.date_range(f"{year_start}-01-01", f"{year_end}-12-31", freq="16D")
    # Vaguely seasonal NDVI around 0.5
    doy = idx.dayofyear.to_numpy()
    ndvi = 0.5 + 0.3 * np.sin(2 * np.pi * (doy - 100) / 365)
    return pd.DataFrame(
        {
            "siteID": site,
            "date": idx,
            "lat": lat,
            "lon": lon,
            "ndvi": ndvi,
        }
    )


def fetch(site: str, lat: float, lon: float, year_start: int, year_end: int):
    try:
        import ee
    except ImportError as exc:
        raise RuntimeError(
            "earthengine-api is not installed. Run `pip install neon-agent-skills[gee]`."
        ) from exc

    ee.Initialize()
    point = ee.Geometry.Point([lon, lat])
    coll = (
        ee.ImageCollection("MODIS/061/MOD13Q1")
        .filterDate(f"{year_start}-01-01", f"{year_end}-12-31")
        .filterBounds(point)
        .select("NDVI")
    )

    def _reduce(img):
        value = img.reduceRegion(ee.Reducer.mean(), point, 250).get("NDVI")
        return ee.Feature(None, {"date": img.date().format("YYYY-MM-dd"), "ndvi": value})

    features = coll.map(_reduce).filter(ee.Filter.notNull(["ndvi"])).getInfo()["features"]

    import pandas as pd

    rows = []
    for f in features:
        props = f["properties"]
        rows.append(
            {
                "siteID": site,
                "date": pd.Timestamp(props["date"]),
                "lat": lat,
                "lon": lon,
                "ndvi": float(props["ndvi"]) * 0.0001,   # MOD13Q1 scale
            }
        )
    return pd.DataFrame(rows)


def _self_test() -> int:
    df = synth("HARV", 42.5, -72.2, 2020, 2020)
    assert len(df) > 0
    assert df["ndvi"].between(0, 1).all()
    print("ok: modis_adapter synth stream bounded")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--site")
    p.add_argument("--lat", type=float)
    p.add_argument("--lon", type=float)
    p.add_argument("--start", type=int)
    p.add_argument("--end", type=int)
    p.add_argument("--synth", action="store_true")
    p.add_argument("--out", type=Path)
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not (args.site and args.start and args.end and args.out):
        p.error("--site, --start, --end, --out required unless --self-test")

    df = (
        synth(args.site, args.lat or 0.0, args.lon or 0.0, args.start, args.end)
        if args.synth
        else fetch(args.site, args.lat or 0.0, args.lon or 0.0, args.start, args.end)
    )
    df.to_parquet(args.out)
    print(f"wrote {len(df)} rows to {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
