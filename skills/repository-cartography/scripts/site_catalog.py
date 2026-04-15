"""Fetch the canonical NEON site list via the API with a markdown fallback.

Usage:

    python skills/repository-cartography/scripts/site_catalog.py --site HARV
    python skills/repository-cartography/scripts/site_catalog.py --domain D01
    python skills/repository-cartography/scripts/site_catalog.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _fallback_sites_md() -> Path:
    return Path(__file__).resolve().parent.parent / "references" / "sites.md"


def _live_sites() -> list[dict]:
    from neon_agent.api_client import NeonApiClient

    client = NeonApiClient.from_env()
    return client.list_sites()


def _offline_sites() -> list[dict]:
    text = _fallback_sites_md().read_text()
    rows: list[dict] = []
    in_table = False
    for line in text.splitlines():
        if line.startswith("| Code"):
            in_table = True
            continue
        if in_table and line.startswith("|---"):
            continue
        if in_table and line.startswith("|"):
            cells = [c.strip() for c in line.strip("|").split("|")]
            if len(cells) >= 4 and cells[0] != "":
                rows.append({
                    "siteCode": cells[0],
                    "siteDescription": cells[1],
                    "domainCode": cells[2],
                    "siteType": cells[3],
                })
        elif in_table and not line.strip():
            in_table = False
    return rows


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--site", help="filter by site code")
    p.add_argument("--domain", help="filter by domain code (e.g. D01)")
    p.add_argument("--offline", action="store_true", help="force markdown fallback")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        rows = _offline_sites()
        assert any(r["siteCode"] == "HARV" for r in rows), "HARV missing from offline fallback"
        print(f"ok: offline fallback has {len(rows)} sites")
        return 0

    try:
        rows = _offline_sites() if args.offline else _live_sites()
    except Exception as exc:  # pragma: no cover - network path
        print(f"live fetch failed ({exc}); falling back to markdown", file=sys.stderr)
        rows = _offline_sites()

    if args.site:
        rows = [r for r in rows if r.get("siteCode") == args.site.upper()]
    if args.domain:
        rows = [r for r in rows if r.get("domainCode") == args.domain.upper()]

    json.dump(rows, sys.stdout, indent=2, default=str)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
