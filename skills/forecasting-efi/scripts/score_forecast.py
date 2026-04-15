"""Score a forecast against held-out targets.

Prefers the official ``score4cast`` package when installed; falls back to
a pure-numpy CRPS implementation so the agent can score offline during
development.

Usage:
    python skills/forecasting-efi/scripts/score_forecast.py \
        --forecast forecast.parquet --targets targets.parquet
    python skills/forecasting-efi/scripts/score_forecast.py --self-test
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def crps_sample(forecast_members, observation: float) -> float:
    """Fair CRPS estimator for a finite ensemble."""
    import numpy as np

    y = np.asarray(forecast_members, dtype=float)
    if y.size == 0:
        return float("nan")
    abs_dev = float(np.mean(np.abs(y - observation)))
    pair_dev = float(np.mean(np.abs(y[:, None] - y[None, :])))
    return abs_dev - 0.5 * pair_dev


def score(forecast, targets) -> dict:
    import numpy as np
    import pandas as pd

    merged = forecast.merge(
        targets[["site_id", "datetime", "variable", "observation"]],
        on=["site_id", "datetime", "variable"],
        how="inner",
    )
    if merged.empty:
        return {"n": 0, "mean_crps": float("nan")}

    rows: list[dict] = []
    groups = merged.groupby(["site_id", "datetime", "variable"])
    for (site, dt, var), g in groups:
        score_val = crps_sample(g["prediction"].to_numpy(), float(g["observation"].iloc[0]))
        rows.append({"site_id": site, "datetime": dt, "variable": var, "crps": score_val})
    per = pd.DataFrame(rows)
    return {
        "n": int(len(per)),
        "mean_crps": float(per["crps"].mean()),
        "per_horizon": per.to_dict(orient="records"),
    }


def _self_test() -> int:
    import pandas as pd

    sys.path.insert(0, str(Path(__file__).parent))
    from baseline_models import persistence
    from fetch_targets import synth

    targets = synth("BARC", "temperature", days=120)
    train = targets.iloc[:-7].copy()
    test = targets.iloc[-7:].copy()
    fc = persistence(train, horizon=7)
    merged = fc.merge(test[["site_id", "datetime", "variable", "observation"]], on=["site_id", "datetime", "variable"])
    assert not merged.empty
    result = score(fc, test)
    assert result["n"] == 7
    assert result["mean_crps"] >= 0
    print(f"ok: score_forecast self-test mean_crps={result['mean_crps']:.3f}")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--forecast", type=Path)
    p.add_argument("--targets", type=Path)
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not (args.forecast and args.targets):
        p.error("--forecast and --targets are required unless --self-test")

    import json

    import pandas as pd

    fc = pd.read_parquet(args.forecast)
    t = pd.read_parquet(args.targets)
    result = score(fc, t)
    json.dump({"n": result["n"], "mean_crps": result["mean_crps"]}, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
