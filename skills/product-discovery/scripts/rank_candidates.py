"""Rank candidate products by site and time overlap with a target plan.

Usage:

    python skills/product-discovery/scripts/rank_candidates.py \
        --products DP1.10022.001 DP1.10003.001 \
        --sites HARV BART \
        --start 2018-01-01 --end 2022-12-31
    python skills/product-discovery/scripts/rank_candidates.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from datetime import date


def _overlap_months(a_start: date, a_end: date, b_start: date, b_end: date) -> int:
    start = max(a_start, b_start)
    end = min(a_end, b_end)
    if start > end:
        return 0
    return (end.year - start.year) * 12 + (end.month - start.month) + 1


def _live_ranking(products: list[str], sites: list[str], start: date, end: date) -> list[dict]:
    from neon_agent.api_client import NeonApiClient

    client = NeonApiClient.from_env()
    out: list[dict] = []
    for pid in products:
        try:
            data = client.get_product(pid)
        except Exception as exc:
            out.append({"productID": pid, "error": str(exc), "score": -1})
            continue
        site_records = data.get("siteCodes", []) or []
        total_overlap = 0
        matched_sites: list[str] = []
        for rec in site_records:
            code = rec.get("siteCode")
            if code not in sites:
                continue
            months_available = rec.get("availableMonths", []) or []
            if not months_available:
                continue
            parts = [m for m in months_available if len(m) == 7]
            if not parts:
                continue
            lo = min(parts)
            hi = max(parts)
            lo_d = date(int(lo[:4]), int(lo[5:7]), 1)
            hi_d = date(int(hi[:4]), int(hi[5:7]), 28)
            overlap = _overlap_months(lo_d, hi_d, start, end)
            if overlap > 0:
                matched_sites.append(code)
                total_overlap += overlap
        out.append({
            "productID": pid,
            "name": data.get("productName"),
            "matched_sites": matched_sites,
            "overlap_months": total_overlap,
            "score": total_overlap * (1 + len(matched_sites)),
        })
    out.sort(key=lambda row: row.get("score", 0), reverse=True)
    return out


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--products", nargs="+")
    p.add_argument("--sites", nargs="+")
    p.add_argument("--start", type=date.fromisoformat)
    p.add_argument("--end", type=date.fromisoformat)
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        # Pure unit test of the overlap helper.
        assert _overlap_months(date(2018, 1, 1), date(2020, 12, 31), date(2019, 6, 1), date(2021, 6, 1)) == 19
        assert _overlap_months(date(2018, 1, 1), date(2018, 12, 31), date(2020, 1, 1), date(2020, 12, 31)) == 0
        print("ok: overlap helper is correct")
        return 0

    if not (args.products and args.sites and args.start and args.end):
        p.error("--products, --sites, --start, --end are required unless --self-test")

    rows = _live_ranking(args.products, args.sites, args.start, args.end)
    json.dump(rows, sys.stdout, indent=2, default=str)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
