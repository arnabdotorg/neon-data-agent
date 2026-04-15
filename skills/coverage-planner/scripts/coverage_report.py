"""Summarize an overlap matrix into a human + machine readable report.

Usage:
    python skills/coverage-planner/scripts/coverage_report.py --matrix matrix.json
    python skills/coverage-planner/scripts/coverage_report.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def summarize(matrix_doc: dict) -> dict:
    matrix = matrix_doc["matrix"]
    products = matrix_doc["products"]
    sites = matrix_doc["sites"]

    per_product: dict[str, dict] = {}
    pairs_with_zero: list[tuple[str, str]] = []
    min_overlap = None
    max_overlap = 0
    total_months = 0

    for pid in products:
        row = matrix[pid]
        site_counts = {s: len(row.get(s, []) or []) for s in sites}
        per_product[pid] = {
            "sites": site_counts,
            "total_months": sum(site_counts.values()),
            "min_per_site": min(site_counts.values()) if site_counts else 0,
            "max_per_site": max(site_counts.values()) if site_counts else 0,
        }
        for s, n in site_counts.items():
            if n == 0:
                pairs_with_zero.append((pid, s))
            total_months += n
            if min_overlap is None or n < min_overlap:
                min_overlap = n
            if n > max_overlap:
                max_overlap = n

    return {
        "per_product": per_product,
        "pairs_with_zero_overlap": pairs_with_zero,
        "total_product_site_months": total_months,
        "min_overlap_months": min_overlap or 0,
        "max_overlap_months": max_overlap,
        "hard_stop": len(pairs_with_zero) > 0,
    }


def _self_test() -> int:
    doc = {
        "matrix": {
            "DP1.10022.001": {"HARV": ["2018-06", "2018-07"], "BART": []},
        },
        "products": ["DP1.10022.001"],
        "sites": ["HARV", "BART"],
    }
    s = summarize(doc)
    assert s["hard_stop"] is True
    assert s["pairs_with_zero_overlap"] == [("DP1.10022.001", "BART")]
    assert s["total_product_site_months"] == 2
    print("ok: coverage_report self-test passed")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--matrix", type=Path)
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not args.matrix:
        p.error("--matrix is required unless --self-test")

    doc = json.loads(args.matrix.read_text())
    json.dump(summarize(doc), sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
