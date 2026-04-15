"""Quick EDA report on a fused, validated dataframe.

Usage:
    python skills/statistical-workflows/scripts/eda_report.py --file fused.parquet --group siteID
    python skills/statistical-workflows/scripts/eda_report.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def report(df, group: str | None) -> dict:
    import numpy as np

    numeric = df.select_dtypes(include=[np.number])
    base: dict = {
        "rows": int(len(df)),
        "columns": list(df.columns),
        "numeric_columns": list(numeric.columns),
        "missing_by_column": {c: int(df[c].isna().sum()) for c in df.columns},
    }
    if group and group in df.columns and not numeric.empty:
        grouped = df.groupby(group)[numeric.columns.tolist()].agg(["count", "mean", "std"])
        base["per_group"] = json.loads(grouped.to_json())
    return base


def _self_test() -> int:
    import pandas as pd

    df = pd.DataFrame(
        {
            "siteID": ["HARV", "HARV", "BART", "BART"],
            "count": [3, 5, 1, 2],
            "precip": [10.0, 12.0, 8.0, 9.0],
        }
    )
    r = report(df, "siteID")
    assert r["rows"] == 4
    assert "per_group" in r
    print("ok: eda_report self-test passed")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--file", type=Path)
    p.add_argument("--group")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not args.file:
        p.error("--file is required unless --self-test")

    import pandas as pd

    df = pd.read_parquet(args.file)
    json.dump(report(df, args.group), sys.stdout, indent=2, default=str)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
