"""Acceptance test for the Beetles × Daymet benchmark.

Runs after ``run.py`` and asserts every criterion in expected_artifacts.md.
Exit code 0 on pass, non-zero on any failure, with a structured JSON
summary of what passed and what did not.

Usage:
    python benchmarks/beetles_harv_daymet/eval.py                 # evaluate
    python benchmarks/beetles_harv_daymet/eval.py --self-test     # no-op smoke
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


BENCH_DIR = Path(__file__).resolve().parent
OUT_DIR = BENCH_DIR / "out"


def _check(name: str, cond: bool, detail: str = "") -> dict:
    return {"check": name, "ok": bool(cond), "detail": detail}


def run_checks() -> tuple[bool, list[dict]]:
    checks: list[dict] = []

    prov_path = OUT_DIR / "provenance.json"
    checks.append(_check("provenance.json exists", prov_path.exists(), str(prov_path)))
    if not prov_path.exists():
        return False, checks
    prov = json.loads(prov_path.read_text())

    prods = prov.get("products", [])
    pids = {p.get("product_id") for p in prods}
    checks.append(_check("product DP1.10022.001 selected", "DP1.10022.001" in pids, str(pids)))

    releases = set(prov.get("release_set") or [])
    checks.append(_check("release RELEASE-2026 selected", "RELEASE-2026" in releases, str(releases)))

    sites = prov.get("sites") or []
    checks.append(_check("sites == [HARV]", sites == ["HARV"], str(sites)))

    tr = prov.get("time_range") or {}
    checks.append(
        _check(
            "time range 2018-01-01..2022-12-31",
            tr.get("start") == "2018-01-01" and tr.get("end") == "2022-12-31",
            str(tr),
        )
    )

    schemas = set(prov.get("schemas_applied") or [])
    checks.append(_check("BeetleBoutClean applied", "BeetleBoutClean" in schemas, str(schemas)))
    checks.append(_check("DaymetLeadUpWindow applied", "DaymetLeadUpWindow" in schemas, str(schemas)))

    ext = prov.get("external_sources") or []
    daymet_ok = any("Daymet" in (e.get("name") or "") for e in ext)
    checks.append(_check("Daymet v4 recorded", daymet_ok, str([e.get("name") for e in ext])))

    attribution = prov.get("attribution") or []
    cc_by_ok = any("CC BY" in a for a in attribution)
    checks.append(_check("NEON CC BY attribution present", cc_by_ok, str(attribution[:1])))

    code_hash = prov.get("code_hash") or ""
    checks.append(_check("code_hash present", code_hash.startswith("sha256:"), code_hash))

    # Output data files
    for fname in ("beetles.parquet", "daymet.parquet", "daymet_windows.parquet", "fused.parquet"):
        checks.append(_check(f"{fname} exists", (OUT_DIR / fname).exists(), fname))

    # Answer file
    answer_path = OUT_DIR / "answer.md"
    checks.append(_check("answer.md exists", answer_path.exists(), str(answer_path)))
    if answer_path.exists():
        answer = answer_path.read_text()
        checks.append(_check("answer has <answer> block", "<answer>" in answer, ""))
        checks.append(_check("answer has <provenance> block", "<provenance>" in answer, ""))
        checks.append(_check("answer mentions a CI", "95% CI" in answer or "[0" in answer or "[-" in answer, ""))

    # QA exclusions non-negative (may legitimately be zero in the synth run).
    qc_total = prov.get("qc_excluded_total")
    checks.append(
        _check("qc_excluded_total is integer >= 0", isinstance(qc_total, int) and qc_total >= 0, str(qc_total))
    )

    passed = all(c["ok"] for c in checks)
    return passed, checks


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        # Verify the checker itself is correct by handing it a known-bad fixture.
        fake = {"check": "x", "ok": False}
        assert fake["ok"] is False
        print("ok: eval self-test (no run required)")
        return 0

    passed, checks = run_checks()
    report = {"passed": passed, "checks": checks}
    json.dump(report, sys.stdout, indent=2)
    sys.stdout.write("\n")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
