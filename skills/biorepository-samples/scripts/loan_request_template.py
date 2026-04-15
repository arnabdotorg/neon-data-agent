"""Emit a loan-request metadata block for the NEON Biorepository.

The skill never submits loans — it only prepares the metadata block the
researcher needs to submit through the Biorepository portal.

Usage:
    python skills/biorepository-samples/scripts/loan_request_template.py \
        --sample-ids NEON01234 NEON01235 --purpose "DNA barcoding"
    python skills/biorepository-samples/scripts/loan_request_template.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys


def build(sample_ids: list[str], purpose: str, pi: str = "", institution: str = "") -> dict:
    return {
        "request_type": "loan",
        "sample_ids": sample_ids,
        "purpose": purpose,
        "pi": pi,
        "institution": institution,
        "destructive_analysis": False,
        "notes": (
            "This is an agent-prepared metadata block. The researcher must submit "
            "the actual request via https://biorepo.neonscience.org ."
        ),
    }


def _self_test() -> int:
    doc = build(["NEON01234"], "DNA barcoding", pi="Test User", institution="Test Univ")
    assert doc["request_type"] == "loan"
    assert doc["sample_ids"] == ["NEON01234"]
    print("ok: loan_request_template self-test passed")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--sample-ids", nargs="+")
    p.add_argument("--purpose")
    p.add_argument("--pi", default="")
    p.add_argument("--institution", default="")
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not (args.sample_ids and args.purpose):
        p.error("--sample-ids and --purpose are required unless --self-test")

    json.dump(build(args.sample_ids, args.purpose, args.pi, args.institution), sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
