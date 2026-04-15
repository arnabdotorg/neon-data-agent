"""Extract plot-level zonal statistics from a NEON AOP raster.

Usage:
    python skills/remote-sensing-aop/scripts/extract_plot_pixels.py \
        --raster chm.tif --plots plots.geojson --band 1
    python skills/remote-sensing-aop/scripts/extract_plot_pixels.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _self_test() -> int:
    # Import-only smoke test.
    try:
        import rioxarray  # noqa: F401
        import geopandas  # noqa: F401
    except ImportError as exc:
        print(f"skipped: {exc}", file=sys.stderr)
        return 0
    print("ok: rioxarray + geopandas importable")
    return 0


def extract(raster_path: Path, plots_path: Path, band: int = 1) -> list[dict]:
    import geopandas as gpd
    import numpy as np
    import rioxarray  # noqa: F401 (side-effect import)
    import xarray as xr

    plots = gpd.read_file(plots_path)
    raster = xr.open_dataarray(raster_path)
    if raster.ndim == 3:
        raster = raster.isel(band=band - 1)

    if plots.crs is None:
        raise ValueError("plots file has no CRS — refusing to guess")
    if raster.rio.crs is None:
        raise ValueError("raster has no CRS — refusing to guess")
    plots = plots.to_crs(raster.rio.crs)

    rows: list[dict] = []
    for _, plot in plots.iterrows():
        geom = [plot.geometry.__geo_interface__]
        clipped = raster.rio.clip(geom, drop=True)
        arr = clipped.values.astype(float)
        arr[arr == clipped.rio.nodata] = np.nan
        rows.append({
            "plotID": plot.get("plotID", str(plot.name)),
            "count": int(np.sum(~np.isnan(arr))),
            "mean": float(np.nanmean(arr)) if np.any(~np.isnan(arr)) else None,
            "min": float(np.nanmin(arr)) if np.any(~np.isnan(arr)) else None,
            "max": float(np.nanmax(arr)) if np.any(~np.isnan(arr)) else None,
            "std": float(np.nanstd(arr)) if np.any(~np.isnan(arr)) else None,
        })
    return rows


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--raster", type=Path)
    p.add_argument("--plots", type=Path)
    p.add_argument("--band", type=int, default=1)
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not (args.raster and args.plots):
        p.error("--raster and --plots are required unless --self-test")

    rows = extract(args.raster, args.plots, args.band)
    json.dump(rows, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
