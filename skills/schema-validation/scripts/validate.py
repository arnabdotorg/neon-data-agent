"""Validate a parquet/csv file against a named schema.

Usage:
    python skills/schema-validation/scripts/validate.py \
        --file data.parquet --schema BeetleBoutClean
    python skills/schema-validation/scripts/validate.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _load(path: Path):
    import pandas as pd

    if path.suffix in {".parquet", ".pq"}:
        return pd.read_parquet(path)
    if path.suffix in {".csv", ".gz"}:
        return pd.read_csv(path)
    raise ValueError(f"unsupported file extension: {path.suffix}")


def _self_test() -> int:
    import pandas as pd

    from neon_agent import schemas
    from neon_agent.errors import ValidationError

    good = pd.DataFrame(
        {
            "siteID": ["HARV"],
            "domainID": ["D01"],
            "collectDate": [pd.Timestamp("2020-06-15")],
            "plotID": ["HARV_013"],
            "boutID": ["HARV.2020.06.bout01"],
            "taxonID": ["CARAUR"],
            "scientificName": ["Carabus auratus"],
            "individualCount": [3],
            "decimalLatitude": [42.5369],
            "decimalLongitude": [-72.1727],
        }
    )
    _ = schemas.enforce(schemas.BeetleBoutClean, good)

    bad = good.copy()
    bad["individualCount"] = [-1]
    try:
        schemas.enforce(schemas.BeetleBoutClean, bad)
    except ValidationError as exc:
        assert exc.schema == "BeetleBoutClean"
        print("ok: schema gate raises on negative individualCount")
        return 0
    print("FAIL: expected ValidationError", file=sys.stderr)
    return 1


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--file", type=Path)
    p.add_argument("--schema")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not (args.file and args.schema):
        p.error("--file and --schema are required unless --self-test")

    from neon_agent import schemas

    schema_cls = getattr(schemas, args.schema, None)
    if schema_cls is None:
        print(f"unknown schema: {args.schema}", file=sys.stderr)
        return 2

    df = _load(args.file)
    try:
        schemas.enforce(schema_cls, df)
    except schemas.ValidationError as exc:  # type: ignore[attr-defined]
        json.dump({"schema": exc.schema, "message": exc.message[:500]}, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 3

    print(f"ok: {len(df):,} rows passed {args.schema}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
