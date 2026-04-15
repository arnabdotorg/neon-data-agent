"""Compute an audit of flag-based exclusions from a stacked NEON dataframe.

Thin CLI around ``neon_agent.qa.audit``.

Usage:
    python skills/qa-qc-guardian/scripts/flag_audit.py --file data.parquet
    python skills/qa-qc-guardian/scripts/flag_audit.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path


def _self_test() -> int:
    import pandas as pd

    from neon_agent.qa import audit

    df = pd.DataFrame(
        {
            "siteID": ["HARV", "HARV", "BART", "BART"],
            "finalQF": [0, 1, 0, 0],
            "sciRvwQF": [0, 0, 0, 1],
            "validCalF": [1, 1, 1, 1],
            "value": [1.0, 2.0, 3.0, 4.0],
        }
    )
    a, excluded, clean = audit(df)
    assert a.total_rows == 4
    assert a.excluded_rows == 2
    assert len(clean) == 2
    print("ok: flag_audit self-test passed")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--file", type=Path)
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not args.file:
        p.error("--file is required unless --self-test")

    import pandas as pd

    from neon_agent.qa import audit

    df = pd.read_parquet(args.file) if args.file.suffix == ".parquet" else pd.read_csv(args.file)
    a, _excluded, _clean = audit(df)
    json.dump(asdict(a), sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
