"""Fuse a bouts dataframe with a daily source into bout-keyed lead-up windows.

This wraps ``neon_agent.windows.build_lead_up_windows`` and adds the CLI
plumbing the agent calls from a skill.

Usage:
    python skills/spatiotemporal-join-planner/scripts/fuse_bouts_with_daily.py \
        --bouts bouts.parquet --daily daymet.parquet --window 30
    python skills/spatiotemporal-join-planner/scripts/fuse_bouts_with_daily.py --self-test
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def _self_test() -> int:
    import pandas as pd

    from neon_agent.windows import LeadUpSpec, build_lead_up_windows

    bouts = pd.DataFrame(
        {
            "siteID": ["HARV", "HARV"],
            "boutID": ["HARV.2020.06.bout01", "HARV.2020.07.bout01"],
            "collectDate": pd.to_datetime(["2020-06-15", "2020-07-15"]),
        }
    )
    daily = pd.DataFrame(
        {
            "siteID": ["HARV"] * 60,
            "date": pd.date_range("2020-05-15", periods=60, freq="D"),
            "precip_mm": [1.0] * 60,
        }
    )
    out = build_lead_up_windows(
        bouts,
        daily,
        spec=LeadUpSpec(window_days=30),
        value_cols={"precip_mm": "sum"},
    )
    assert len(out) == 2
    assert "precip_mm_sum" in out.columns
    # 30 days * 1.0 mm == 30 mm in each window
    assert all(out["precip_mm_sum"] == 30.0)
    print("ok: fuse_bouts_with_daily self-test passed")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--bouts", type=Path)
    p.add_argument("--daily", type=Path)
    p.add_argument("--window", type=int, default=30)
    p.add_argument("--value-col", default="precip_mm")
    p.add_argument("--agg", default="sum", choices=["sum", "mean", "min", "max"])
    p.add_argument("--out", type=Path)
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not (args.bouts and args.daily and args.out):
        p.error("--bouts, --daily, and --out are required unless --self-test")

    import pandas as pd

    from neon_agent.windows import LeadUpSpec, build_lead_up_windows

    bouts = pd.read_parquet(args.bouts)
    daily = pd.read_parquet(args.daily)
    out = build_lead_up_windows(
        bouts,
        daily,
        spec=LeadUpSpec(window_days=args.window),
        value_cols={args.value_col: args.agg},
    )
    out.to_parquet(args.out)
    print(f"wrote {len(out)} rows to {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
