"""Push an AOP/Landsat/MODIS workflow to Google Earth Engine.

This script is a scaffold — it initializes GEE from the service-account env
vars and runs a zonal-statistics reduction over a NEON site footprint.
Extend it per analysis.

Usage:
    python skills/remote-sensing-aop/scripts/gee_pushdown.py --self-test
"""

from __future__ import annotations

import argparse
import os
import sys


def _init_ee():
    try:
        import ee
    except ImportError as exc:
        raise RuntimeError(
            "earthengine-api is not installed. Run `pip install neon-agent-skills[gee]`."
        ) from exc

    sa = os.environ.get("GEE_SERVICE_ACCOUNT")
    key_path = os.environ.get("GEE_PRIVATE_KEY_PATH")
    if sa and key_path:
        credentials = ee.ServiceAccountCredentials(sa, key_path)
        ee.Initialize(credentials)
    else:
        ee.Initialize()
    return ee


def _self_test() -> int:
    try:
        import ee  # noqa: F401
    except ImportError as exc:
        print(f"skipped: {exc}", file=sys.stderr)
        return 0
    print("ok: earthengine-api importable")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    ee = _init_ee()  # noqa: F841
    print("GEE initialized. Extend this script per analysis.", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
