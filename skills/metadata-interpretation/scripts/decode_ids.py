"""Decode NEON ID strings into structured parts.

Usage:
    python skills/metadata-interpretation/scripts/decode_ids.py DP1.10022.001
    python skills/metadata-interpretation/scripts/decode_ids.py HARV_013
    python skills/metadata-interpretation/scripts/decode_ids.py --self-test
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from typing import Any


PRODUCT_RE = re.compile(r"^DP(?P<level>\d)\.(?P<number>\d{5})\.(?P<rev>\d{3})$")
SITE_RE = re.compile(r"^[A-Z]{4}$")
DOMAIN_RE = re.compile(r"^D\d{2}$")
PLOT_RE = re.compile(r"^(?P<site>[A-Z]{4})_(?P<num>\d{3})$")
HOR_VER_RE = re.compile(r"^\d{3}$")


def decode(ident: str) -> dict[str, Any]:
    if m := PRODUCT_RE.match(ident):
        return {
            "kind": "productCode",
            "level": f"L{m.group('level')}",
            "number": m.group("number"),
            "revision": m.group("rev"),
        }
    if SITE_RE.match(ident):
        return {"kind": "siteCode", "siteCode": ident}
    if DOMAIN_RE.match(ident):
        return {"kind": "domainCode", "domainCode": ident}
    if m := PLOT_RE.match(ident):
        return {"kind": "plotID", "siteCode": m.group("site"), "plotNumber": m.group("num")}
    if HOR_VER_RE.match(ident):
        return {"kind": "horOrVerPosition", "raw": ident}
    return {"kind": "unknown", "raw": ident}


def _self_test() -> int:
    assert decode("DP1.10022.001")["kind"] == "productCode"
    assert decode("DP1.10022.001")["level"] == "L1"
    assert decode("HARV")["kind"] == "siteCode"
    assert decode("D01")["kind"] == "domainCode"
    assert decode("HARV_013")["kind"] == "plotID"
    assert decode("540")["kind"] == "horOrVerPosition"
    assert decode("nonsense")["kind"] == "unknown"
    print("ok: decode_ids self-test passed")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("ident", nargs="?")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not args.ident:
        p.error("ident is required unless --self-test")

    json.dump(decode(args.ident), sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
