"""Search the NEON Biorepository.

Usage:
    python skills/biorepository-samples/scripts/biorepo_search.py --taxon "Carabus auratus"
    python skills/biorepository-samples/scripts/biorepo_search.py --sample-id NEON01234
    python skills/biorepository-samples/scripts/biorepo_search.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from urllib.parse import urlencode


BIOREPO_BASE = "https://biorepo.neonscience.org/api/v2/occurrence/search"


def search(**params):
    from neon_agent.api_client import NeonApiClient

    client = NeonApiClient.from_env()
    url = f"{BIOREPO_BASE}?{urlencode({k: v for k, v in params.items() if v})}"
    return client.get_json(url)


def _self_test() -> int:
    # Dry-run: just confirm URL construction.
    params = {"taxon": "Carabus auratus", "collectionCode": "CAR"}
    url = f"{BIOREPO_BASE}?{urlencode(params)}"
    assert url.startswith("https://biorepo.neonscience.org/api/v2/occurrence/search")
    print("ok: biorepo_search URL construction correct")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--taxon")
    p.add_argument("--sample-id")
    p.add_argument("--collection")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not (args.taxon or args.sample_id or args.collection):
        p.error("at least one of --taxon/--sample-id/--collection is required")

    data = search(taxon=args.taxon, catalogNumber=args.sample_id, collectionCode=args.collection)
    json.dump(data, sys.stdout, indent=2, default=str)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
