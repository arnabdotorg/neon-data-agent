"""Canonical baselines for the EFI-NEON Forecasting Challenge.

Two baselines:

- **Persistence**: the last observed value, with Gaussian noise whose variance
  equals the training residual variance.
- **Climatology**: the day-of-year mean over the training window, with Gaussian
  noise equal to the day-of-year standard deviation.

Both emit ensemble forecasts in the challenge-expected long format.

Usage:
    python skills/forecasting-efi/scripts/baseline_models.py \
        --targets targets.parquet --horizon 30 --kind persistence
    python skills/forecasting-efi/scripts/baseline_models.py --self-test
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def persistence(targets, horizon: int, ensemble: int = 31):
    import numpy as np
    import pandas as pd

    last = targets.iloc[-1]
    resid = targets["observation"].diff().dropna()
    sigma = float(resid.std() or 0.1)
    start = pd.Timestamp(last["datetime"]) + pd.Timedelta(days=1)
    horizons = pd.date_range(start, periods=horizon, freq="D")
    rng = np.random.default_rng(0)
    rows = []
    for t in horizons:
        members = rng.normal(last["observation"], sigma, size=ensemble)
        for i, m in enumerate(members):
            rows.append({
                "site_id": last["site_id"],
                "variable": last["variable"],
                "datetime": t,
                "family": "sample",
                "parameter": i,
                "prediction": float(m),
            })
    return pd.DataFrame(rows)


def climatology(targets, horizon: int, ensemble: int = 31):
    import numpy as np
    import pandas as pd

    df = targets.copy()
    df["doy"] = pd.to_datetime(df["datetime"]).dt.dayofyear
    grouped = df.groupby("doy")["observation"]
    clim = grouped.mean().to_dict()
    sd = grouped.std().fillna(grouped.std().mean() or 0.1).to_dict()
    last = pd.Timestamp(targets.iloc[-1]["datetime"])
    horizons = pd.date_range(last + pd.Timedelta(days=1), periods=horizon, freq="D")
    rng = np.random.default_rng(1)
    rows = []
    for t in horizons:
        doy = t.dayofyear
        mu = clim.get(doy, float(targets["observation"].mean()))
        sigma = sd.get(doy, 0.1)
        for i, m in enumerate(rng.normal(mu, sigma, size=ensemble)):
            rows.append({
                "site_id": targets.iloc[-1]["site_id"],
                "variable": targets.iloc[-1]["variable"],
                "datetime": t,
                "family": "sample",
                "parameter": i,
                "prediction": float(m),
            })
    return pd.DataFrame(rows)


def _self_test() -> int:
    import pandas as pd

    sys.path.insert(0, str(Path(__file__).parent))
    from fetch_targets import synth

    targets = synth("BARC", "temperature", days=120)
    p_fc = persistence(targets, horizon=7)
    c_fc = climatology(targets, horizon=7)
    assert len(p_fc) == 7 * 31
    assert len(c_fc) == 7 * 31
    assert {"site_id", "datetime", "family", "parameter", "prediction"}.issubset(p_fc.columns)
    print("ok: baseline_models self-test passed")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--targets", type=Path)
    p.add_argument("--horizon", type=int, default=30)
    p.add_argument("--kind", choices=["persistence", "climatology"], default="persistence")
    p.add_argument("--out", type=Path)
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not (args.targets and args.out):
        p.error("--targets and --out are required unless --self-test")

    import pandas as pd

    t = pd.read_parquet(args.targets)
    fc = persistence(t, args.horizon) if args.kind == "persistence" else climatology(t, args.horizon)
    fc.to_parquet(args.out)
    print(f"wrote {len(fc)} forecast rows to {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
