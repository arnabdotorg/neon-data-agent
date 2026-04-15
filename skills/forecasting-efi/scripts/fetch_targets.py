"""Stub: fetch the challenge target file for a given theme.

In production this downloads from the EFI S3 target bucket. For the
self-test we generate a tiny synthetic target frame so the agent can
exercise the scoring path offline.

Usage:
    python skills/forecasting-efi/scripts/fetch_targets.py --theme aquatics --site BARC
    python skills/forecasting-efi/scripts/fetch_targets.py --self-test
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def synth(site: str, variable: str, days: int = 180):
    import numpy as np
    import pandas as pd

    idx = pd.date_range("2020-01-01", periods=days, freq="D")
    # A seasonal signal + noise.
    doy = idx.dayofyear.to_numpy()
    signal = 10 + 5 * np.sin(2 * np.pi * (doy - 80) / 365) + np.random.default_rng(0).normal(0, 0.5, size=days)
    return pd.DataFrame({"site_id": site, "datetime": idx, "variable": variable, "observation": signal})


def _self_test() -> int:
    df = synth("BARC", "temperature", days=30)
    assert len(df) == 30
    assert {"site_id", "datetime", "variable", "observation"}.issubset(df.columns)
    print("ok: fetch_targets synth stream has expected columns")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--theme")
    p.add_argument("--site")
    p.add_argument("--variable", default="temperature")
    p.add_argument("--days", type=int, default=180)
    p.add_argument("--out", type=Path)
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not (args.site and args.out):
        p.error("--site and --out required unless --self-test")

    df = synth(args.site, args.variable, args.days)
    df.to_parquet(args.out)
    print(f"wrote {len(df)} target rows to {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
