"""Fetch a NEON document or list documents associated with a product.

Usage:
    python skills/documentation-interpreter/scripts/fetch_doc.py --doc-id NEON.DOC.001113
    python skills/documentation-interpreter/scripts/fetch_doc.py --for-product DP1.10022.001
    python skills/documentation-interpreter/scripts/fetch_doc.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys


def _list_docs_for_product(product_id: str) -> list[dict]:
    from neon_agent.api_client import NeonApiClient

    client = NeonApiClient.from_env()
    data = client.get_product(product_id)
    docs = data.get("specs") or data.get("keywords") or []
    return [{"docID": d.get("specNumber", d) if isinstance(d, dict) else d,
             "name": d.get("specName", "") if isinstance(d, dict) else ""} for d in docs]


def _fetch_doc(doc_id: str) -> dict:
    from neon_agent.api_client import NeonApiClient

    client = NeonApiClient.from_env()
    return client.get_json(f"documents/{doc_id}")


def _self_test() -> int:
    # No network: only sanity-check argparse plumbing.
    args = _parser().parse_args(["--self-test"])
    assert args.self_test
    print("ok: fetch_doc argparse ok")
    return 0


def _parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser()
    p.add_argument("--doc-id")
    p.add_argument("--for-product")
    p.add_argument("--self-test", action="store_true")
    return p


def main(argv: list[str] | None = None) -> int:
    args = _parser().parse_args(argv)

    if args.self_test:
        return _self_test()

    if args.for_product:
        rows = _list_docs_for_product(args.for_product)
        json.dump(rows, sys.stdout, indent=2)
        sys.stdout.write("\n")
        return 0

    if args.doc_id:
        data = _fetch_doc(args.doc_id)
        json.dump(data, sys.stdout, indent=2, default=str)
        sys.stdout.write("\n")
        return 0

    _parser().print_help()
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
