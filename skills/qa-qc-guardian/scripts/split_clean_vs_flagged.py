"""Split a stacked dataframe into clean and excluded frames + register exclusions.

This is the workflow entry point most skills should call.

Usage:
    python skills/qa-qc-guardian/scripts/split_clean_vs_flagged.py --file x.parquet --product DP1.10022.001
    python skills/qa-qc-guardian/scripts/split_clean_vs_flagged.py --self-test
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


def _self_test() -> int:
    import pandas as pd

    from neon_agent.qa import audit

    df = pd.DataFrame(
        {
            "siteID": ["HARV", "HARV", "BART"],
            "finalQF": [0, 1, 0],
            "sciRvwQF": [0, 0, 1],
            "value": [1.0, 2.0, 3.0],
        }
    )
    a, excluded, clean = audit(df)
    assert a.total_rows == 3
    assert a.excluded_rows == 2
    assert len(clean) == 1
    print("ok: split_clean_vs_flagged self-test passed")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--file", type=Path)
    p.add_argument("--product")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not (args.file and args.product):
        p.error("--file and --product are required unless --self-test")

    import pandas as pd

    from neon_agent.errors import QCError
    from neon_agent.provenance import ProvenanceLogger, QCExclusion
    from neon_agent.qa import audit

    df = pd.read_parquet(args.file) if args.file.suffix == ".parquet" else pd.read_csv(args.file)
    a, excluded, clean = audit(df)

    logger = ProvenanceLogger()
    for flag, n in a.per_flag_counts.items():
        if n > 0:
            logger.record_exclusion(
                QCExclusion(
                    product_id=args.product,
                    flag_column=flag,
                    reason=f"{flag} != 0",
                    excluded_count=n,
                    total_count=a.total_rows,
                )
            )

    print(f"total={a.total_rows} clean={len(clean)} excluded={a.excluded_rows}", file=sys.stderr)

    if a.excluded_rows == a.total_rows and a.total_rows > 0:
        raise QCError(
            product_id=args.product,
            flag_column="any",
            excluded_count=a.excluded_rows,
            reason="all rows failed QA — analysis cannot proceed",
        )

    clean.to_parquet(args.file.with_suffix(".clean.parquet"))
    excluded.to_parquet(args.file.with_suffix(".excluded.parquet"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
