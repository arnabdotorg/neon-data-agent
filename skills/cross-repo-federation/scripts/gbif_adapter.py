"""GBIF occurrence adapter (stub).

Usage:
    python skills/cross-repo-federation/scripts/gbif_adapter.py \
        --taxon "Carabus auratus" --country US --limit 500
    python skills/cross-repo-federation/scripts/gbif_adapter.py --self-test
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path


GBIF_URL = "https://api.gbif.org/v1/occurrence/search"


def fetch(taxon: str, country: str = "US", limit: int = 500):
    import pandas as pd
    import requests

    out: list[dict] = []
    offset = 0
    while len(out) < limit:
        resp = requests.get(
            GBIF_URL,
            params={
                "scientificName": taxon,
                "country": country,
                "hasCoordinate": "true",
                "limit": min(300, limit - len(out)),
                "offset": offset,
            },
            timeout=60,
        )
        resp.raise_for_status()
        data = resp.json()
        if not data.get("results"):
            break
        out.extend(data["results"])
        offset += len(data["results"])
        if data.get("endOfRecords"):
            break
    return pd.DataFrame(
        [
            {
                "taxon": r.get("scientificName"),
                "eventDate": r.get("eventDate"),
                "decimalLatitude": r.get("decimalLatitude"),
                "decimalLongitude": r.get("decimalLongitude"),
                "coordinateUncertaintyInMeters": r.get("coordinateUncertaintyInMeters"),
                "gbifID": r.get("gbifID"),
            }
            for r in out
        ]
    )


def _self_test() -> int:
    try:
        import requests  # noqa: F401
    except ImportError:
        print("skipped: requests missing", file=sys.stderr)
        return 0
    print("ok: gbif_adapter imports ok")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--taxon")
    p.add_argument("--country", default="US")
    p.add_argument("--limit", type=int, default=500)
    p.add_argument("--out", type=Path)
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not (args.taxon and args.out):
        p.error("--taxon and --out are required unless --self-test")

    df = fetch(args.taxon, args.country, args.limit)
    df.to_parquet(args.out)
    print(f"wrote {len(df)} occurrences to {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
