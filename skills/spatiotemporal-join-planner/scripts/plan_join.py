"""Emit a structured join plan from a lightweight spec, without touching data.

Usage:
    python skills/spatiotemporal-join-planner/scripts/plan_join.py \
        --bouts-product DP1.10022.001 --source daymet --window 30
    python skills/spatiotemporal-join-planner/scripts/plan_join.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass


@dataclass
class JoinPlan:
    bouts_product: str
    source: str
    window_days: int
    aggregation: str
    spatial_unit: str
    target_crs: str
    notes: list[str]


_DEFAULTS = {
    "daymet": {"aggregation": "sum", "unit": "mm", "notes": ["Daymet v4 daily precipitation"]},
    "usgs-nwis": {"aggregation": "mean", "unit": "cfs", "notes": ["USGS daily discharge"]},
    "modis-ndvi": {"aggregation": "mean", "unit": "ndvi", "notes": ["MODIS 16-day NDVI"]},
}


def plan(bouts_product: str, source: str, window_days: int) -> JoinPlan:
    defaults = _DEFAULTS.get(source, {"aggregation": "mean", "unit": "", "notes": []})
    return JoinPlan(
        bouts_product=bouts_product,
        source=source,
        window_days=window_days,
        aggregation=defaults["aggregation"],
        spatial_unit="site",
        target_crs="EPSG:4326",
        notes=list(defaults["notes"]) + [f"Window = {window_days}d lead-up to bout collectDate"],
    )


def _self_test() -> int:
    p = plan("DP1.10022.001", "daymet", 30)
    assert p.aggregation == "sum"
    assert p.window_days == 30
    assert any("Daymet" in n for n in p.notes)
    print("ok: plan_join self-test passed")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--bouts-product")
    p.add_argument("--source")
    p.add_argument("--window", type=int, default=30)
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not (args.bouts_product and args.source):
        p.error("--bouts-product and --source are required unless --self-test")

    out = plan(args.bouts_product, args.source, args.window)
    json.dump(asdict(out), sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
