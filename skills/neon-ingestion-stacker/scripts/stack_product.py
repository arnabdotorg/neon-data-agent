"""CLI around neon_agent.stacking.load_by_product.

Usage:
    python skills/neon-ingestion-stacker/scripts/stack_product.py \
        --product DP1.10022.001 --sites HARV --start 2018-01 --end 2022-12
    python skills/neon-ingestion-stacker/scripts/stack_product.py --self-test
"""

from __future__ import annotations

import argparse
import sys


def _self_test() -> int:
    # Dry-run: confirm the wrapper is importable and parameter plumbing works.
    from neon_agent import stacking
    assert hasattr(stacking, "load_by_product")
    print("ok: stacking.load_by_product is importable")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--product")
    p.add_argument("--sites", nargs="+")
    p.add_argument("--start", help="YYYY-MM")
    p.add_argument("--end", help="YYYY-MM")
    p.add_argument("--release", default="RELEASE-2026")
    p.add_argument("--include-provisional", action="store_true")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not (args.product and args.sites and args.start and args.end):
        p.error("--product, --sites, --start, --end are required unless --self-test")

    from neon_agent.stacking import load_by_product

    result = load_by_product(
        product_id=args.product,
        sites=args.sites,
        start_date=args.start,
        end_date=args.end,
        release=args.release,
        include_provisional=args.include_provisional,
    )
    for name, df in result.tables.items():
        print(f"{name}: {len(df):,} rows, columns={list(df.columns)[:8]}...", file=sys.stderr)
    print(f"download_path={result.download_path}", file=sys.stderr)
    print(result.citation)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
