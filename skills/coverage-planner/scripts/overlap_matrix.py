"""Compute a product × site overlap matrix against a requested window.

Usage:
    python skills/coverage-planner/scripts/overlap_matrix.py \
        --products DP1.10022.001 --sites HARV --start 2018-01 --end 2022-12
    python skills/coverage-planner/scripts/overlap_matrix.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from typing import Any


def _year_month_range(start: str, end: str) -> list[str]:
    from datetime import date

    def _parse(s: str) -> date:
        y, m = s.split("-")
        return date(int(y), int(m), 1)

    out: list[str] = []
    cur = _parse(start)
    last = _parse(end)
    while cur <= last:
        out.append(f"{cur.year:04d}-{cur.month:02d}")
        if cur.month == 12:
            cur = cur.replace(year=cur.year + 1, month=1)
        else:
            cur = cur.replace(month=cur.month + 1)
    return out


def compute_matrix(products: list[str], sites: list[str], start: str, end: str) -> dict[str, Any]:
    from neon_agent.api_client import NeonApiClient

    client = NeonApiClient.from_env()
    window = set(_year_month_range(start, end))
    matrix: dict[str, dict[str, list[str]]] = {}

    for pid in products:
        matrix[pid] = {}
        try:
            data = client.get_product(pid)
        except Exception as exc:
            for s in sites:
                matrix[pid][s] = []
            matrix[pid]["_error"] = str(exc)  # type: ignore[assignment]
            continue
        site_records = data.get("siteCodes", []) or []
        site_avail = {rec.get("siteCode"): set(rec.get("availableMonths", []) or []) for rec in site_records}
        for s in sites:
            overlap = sorted(window & site_avail.get(s, set()))
            matrix[pid][s] = overlap

    return {
        "window": {"start": start, "end": end, "months": sorted(window)},
        "products": products,
        "sites": sites,
        "matrix": matrix,
    }


def _self_test() -> int:
    months = _year_month_range("2020-01", "2020-12")
    assert len(months) == 12
    assert months[0] == "2020-01"
    assert months[-1] == "2020-12"
    print("ok: year-month range helper correct")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--products", nargs="+")
    p.add_argument("--sites", nargs="+")
    p.add_argument("--start", help="YYYY-MM")
    p.add_argument("--end", help="YYYY-MM")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not (args.products and args.sites and args.start and args.end):
        p.error("--products, --sites, --start, --end required unless --self-test")

    result = compute_matrix(args.products, args.sites, args.start, args.end)
    json.dump(result, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
