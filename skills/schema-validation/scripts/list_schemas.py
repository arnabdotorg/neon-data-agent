"""Enumerate the pandera schemas registered in neon_agent.schemas.

Usage:
    python skills/schema-validation/scripts/list_schemas.py
    python skills/schema-validation/scripts/list_schemas.py --self-test
"""

from __future__ import annotations

import argparse
import inspect
import json
import sys


def _list_schemas() -> list[dict[str, str]]:
    import pandera.pandas as pa

    from neon_agent import schemas

    out: list[dict[str, str]] = []
    for name, obj in inspect.getmembers(schemas):
        if inspect.isclass(obj) and issubclass(obj, pa.DataFrameModel) and obj is not pa.DataFrameModel:
            out.append({"name": name, "doc": (obj.__doc__ or "").strip()})
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    rows = _list_schemas()

    if args.self_test:
        names = {r["name"] for r in rows}
        for expected in {"NeonObservationBase", "QAClean", "GeoAligned", "BeetleBoutClean", "DaymetLeadUpWindow"}:
            assert expected in names, f"missing schema: {expected}"
        print(f"ok: all expected schemas present ({len(rows)} total)")
        return 0

    json.dump(rows, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
