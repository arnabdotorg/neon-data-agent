"""Search NEON products by free-text with an offline markdown fallback.

Usage:

    python skills/product-discovery/scripts/search_products.py "ground beetle"
    python skills/product-discovery/scripts/search_products.py --offline canopy
    python skills/product-discovery/scripts/search_products.py --self-test
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

INDEX_MD = Path(__file__).resolve().parent.parent / "references" / "product_index.md"


def _parse_offline_index() -> list[dict[str, str]]:
    rows: list[dict[str, str]] = []
    in_table = False
    for line in INDEX_MD.read_text().splitlines():
        if line.startswith("| Product ID"):
            in_table = True
            continue
        if in_table and line.startswith("|---"):
            continue
        if in_table and line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) >= 6 and cells[0].startswith("DP"):
                rows.append({
                    "productID": cells[0],
                    "name": cells[1],
                    "system": cells[2],
                    "theme": cells[3],
                    "cadence": cells[4],
                    "primary_docs": cells[5],
                })
        elif in_table and not line.strip():
            in_table = False
    return rows


def _offline_search(query: str) -> list[dict[str, str]]:
    query = query.lower()
    tokens = re.findall(r"[a-z0-9]+", query)
    rows = _parse_offline_index()
    matches: list[tuple[int, dict[str, str]]] = []
    for row in rows:
        blob = " ".join(row.values()).lower()
        score = sum(1 for t in tokens if t in blob)
        if score > 0:
            matches.append((score, row))
    matches.sort(key=lambda pair: pair[0], reverse=True)
    return [row for _, row in matches]


def _live_search(query: str) -> list[dict]:
    from neon_agent.api_client import NeonApiClient

    client = NeonApiClient.from_env()
    products = client.list_products()
    q = query.lower()
    tokens = re.findall(r"[a-z0-9]+", q)
    hits: list[tuple[int, dict]] = []
    for p in products:
        blob = " ".join([
            str(p.get("productCode", "")),
            str(p.get("productName", "")),
            str(p.get("productDescription", "")),
            str(p.get("productScienceTeam", "")),
            " ".join(p.get("themes", []) or []),
        ]).lower()
        score = sum(1 for t in tokens if t in blob)
        if score > 0:
            hits.append((score, {
                "productID": p.get("productCode"),
                "name": p.get("productName"),
                "system": p.get("productScienceTeam", ""),
                "theme": ", ".join(p.get("themes", []) or []),
                "cadence": "",
                "primary_docs": "",
                "site_count": len(p.get("siteCodes", []) or []),
            }))
    hits.sort(key=lambda pair: pair[0], reverse=True)
    return [row for _, row in hits]


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("query", nargs="?", help="search phrase")
    p.add_argument("--offline", action="store_true")
    p.add_argument("--self-test", action="store_true")
    p.add_argument("--limit", type=int, default=10)
    args = p.parse_args(argv)

    if args.self_test:
        rows = _offline_search("ground beetle")
        assert any(r["productID"] == "DP1.10022.001" for r in rows)
        print("ok: offline search returns DP1.10022.001 for 'ground beetle'")
        return 0

    if not args.query:
        p.error("query is required unless --self-test")

    try:
        rows = _offline_search(args.query) if args.offline else _live_search(args.query)
    except Exception as exc:  # pragma: no cover - network
        print(f"live search failed ({exc}); falling back offline", file=sys.stderr)
        rows = _offline_search(args.query)

    json.dump(rows[: args.limit], sys.stdout, indent=2, default=str)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
