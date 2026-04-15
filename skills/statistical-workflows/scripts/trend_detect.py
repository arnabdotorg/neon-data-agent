"""Mann-Kendall monotonic trend test + OLS slope with CI.

Usage:
    python skills/statistical-workflows/scripts/trend_detect.py --file ts.parquet --value precip_mm_sum
    python skills/statistical-workflows/scripts/trend_detect.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from math import sqrt
from pathlib import Path


def mann_kendall(x) -> dict:
    import numpy as np

    x = np.asarray(x, dtype=float)
    n = len(x)
    if n < 10:
        return {"n": int(n), "tau": None, "p_value": None, "verdict": "too_few"}
    s = 0
    for i in range(n - 1):
        s += np.sum(np.sign(x[i + 1 :] - x[i]))
    var_s = n * (n - 1) * (2 * n + 5) / 18.0
    if s > 0:
        z = (s - 1) / sqrt(var_s)
    elif s < 0:
        z = (s + 1) / sqrt(var_s)
    else:
        z = 0.0
    # Two-tailed normal p-value via erfc.
    from math import erfc
    p = erfc(abs(z) / sqrt(2.0))
    verdict = "increasing" if z > 1.96 else "decreasing" if z < -1.96 else "no_trend"
    return {"n": int(n), "z": float(z), "p_value": float(p), "verdict": verdict}


def ols_slope(x, y) -> dict:
    import numpy as np

    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    n = len(x)
    if n < 3:
        return {"n": int(n), "slope": None, "ci95": None}
    xm, ym = x.mean(), y.mean()
    sxx = float(((x - xm) ** 2).sum())
    if sxx == 0:
        return {"n": int(n), "slope": None, "ci95": None}
    slope = float(((x - xm) * (y - ym)).sum() / sxx)
    yhat = ym + slope * (x - xm)
    resid = y - yhat
    dof = max(1, n - 2)
    s2 = float((resid**2).sum() / dof)
    se = sqrt(s2 / sxx)
    return {"n": int(n), "slope": slope, "se": se, "ci95": [slope - 1.96 * se, slope + 1.96 * se]}


def _self_test() -> int:
    import numpy as np

    rng = np.random.default_rng(0)
    t = np.arange(50)
    y = 2.0 + 0.1 * t + rng.normal(0, 0.5, 50)
    mk = mann_kendall(y)
    assert mk["verdict"] == "increasing"
    ols = ols_slope(t, y)
    assert ols["slope"] is not None and 0.08 < ols["slope"] < 0.12
    print(f"ok: trend_detect self-test (slope={ols['slope']:.3f})")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--file", type=Path)
    p.add_argument("--value")
    p.add_argument("--time", default="collectDate")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not (args.file and args.value):
        p.error("--file and --value are required unless --self-test")

    import pandas as pd

    df = pd.read_parquet(args.file).sort_values(args.time)
    y = df[args.value].to_numpy()
    t = pd.to_datetime(df[args.time]).astype("int64").to_numpy() / 1e9 / 86400
    out = {"mann_kendall": mann_kendall(y), "ols_slope_per_day": ols_slope(t, y)}
    json.dump(out, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
