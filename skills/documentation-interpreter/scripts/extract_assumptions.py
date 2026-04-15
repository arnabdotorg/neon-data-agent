"""Heuristic extractor for assumptions and caveats from a NEON doc body.

This is intentionally cheap: a regex sweep over common doc patterns,
not an NLP model. The LLM is expected to read the full digest for
nuance; this script just captures the high-signal structural cues.

Usage:
    python skills/documentation-interpreter/scripts/extract_assumptions.py --text-file path/to/doc.txt
    python skills/documentation-interpreter/scripts/extract_assumptions.py --self-test
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict, dataclass, field
from pathlib import Path


ASSUMPTION_PATTERNS = [
    re.compile(r"(?i)^\s*assumption[s]?[:\-]\s*(.+)$", re.MULTILINE),
    re.compile(r"(?i)we assume that (.+?[.\n])", re.MULTILINE),
    re.compile(r"(?i)it is assumed (.+?[.\n])", re.MULTILINE),
]

CAVEAT_PATTERNS = [
    re.compile(r"(?i)^\s*caveat[s]?[:\-]\s*(.+)$", re.MULTILINE),
    re.compile(r"(?i)^\s*warning[:\-]\s*(.+)$", re.MULTILINE),
    re.compile(r"(?i)users? should not (.+?[.\n])", re.MULTILINE),
    re.compile(r"(?i)do not interpret (.+?[.\n])", re.MULTILINE),
]

VARIABLE_PATTERNS = [
    re.compile(r"(?i)^\s*([A-Za-z][A-Za-z0-9_]{2,})\s*[:\-]\s*(.+)$", re.MULTILINE),
]


@dataclass
class Digest:
    assumptions: list[str] = field(default_factory=list)
    caveats: list[str] = field(default_factory=list)
    variables: dict[str, str] = field(default_factory=dict)


def extract(text: str) -> Digest:
    d = Digest()
    for pat in ASSUMPTION_PATTERNS:
        for m in pat.finditer(text):
            d.assumptions.append(m.group(1).strip())
    for pat in CAVEAT_PATTERNS:
        for m in pat.finditer(text):
            d.caveats.append(m.group(1).strip())
    # Only capture variable definitions that look like fieldName: description.
    for pat in VARIABLE_PATTERNS:
        for m in pat.finditer(text):
            key, desc = m.group(1), m.group(2).strip()
            if len(desc) > 8 and key[0].islower():
                d.variables.setdefault(key, desc)
    return d


def _self_test() -> int:
    sample = """
    Assumption: sensors are calibrated quarterly.
    Caveat: do not interpret zero-counts as true absence of beetles.
    boutID: unique identifier for a sampling bout
    individualCount: integer count of observed individuals
    """
    d = extract(sample)
    assert any("calibrated" in a for a in d.assumptions)
    assert any("zero-counts" in c for c in d.caveats)
    assert "boutID" in d.variables
    print("ok: extract_assumptions self-test passed")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--text-file", type=Path)
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not args.text_file:
        p.error("--text-file is required unless --self-test")

    text = args.text_file.read_text()
    d = extract(text)
    json.dump(asdict(d), sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
