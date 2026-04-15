"""Build and emit a provenance footer.

Usage:
    python skills/provenance-reporter/scripts/emit_footer.py \
        --config run_provenance.json --out provenance.json
    python skills/provenance-reporter/scripts/emit_footer.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def _self_test() -> int:
    from neon_agent.errors import ProvenanceError
    from neon_agent.provenance import (
        ExternalSourceRef,
        ProductRef,
        ProvenanceLogger,
        QCExclusion,
    )

    logger = ProvenanceLogger()

    # Missing: logger has no products yet.
    try:
        logger.emit()
    except ProvenanceError as exc:
        assert "products" in exc.missing_fields

    logger.record_product(
        ProductRef(
            product_id="DP1.10022.001",
            doi="10.48443/xxxxx",
            release="RELEASE-2026",
            attribution="NEON ... CC BY 4.0",
        )
    )
    logger.record_external(
        ExternalSourceRef(
            name="Daymet v4",
            url="https://daymet.ornl.gov/",
            citation="Thornton, M.M. et al. (2022) ...",
            version="v4",
        )
    )
    logger.record_sites(["HARV"])
    logger.record_time_range("2018-01-01", "2022-12-31")
    logger.record_exclusion(
        QCExclusion(
            product_id="DP1.10022.001",
            flag_column="sampleCondition",
            reason="sampleCondition != OK",
            excluded_count=42,
            total_count=1874,
        )
    )
    logger.record_schema("BeetleBoutClean")
    logger.record_schema("DaymetLeadUpWindow")
    logger.note("Window choice = 30d; 60d sensitivity survives")

    footer = logger.emit(code_hash="sha256:fake")
    assert footer["release_set"] == ["RELEASE-2026"]
    assert footer["qc_excluded_total"] == 42
    assert "BeetleBoutClean" in footer["schemas_applied"]
    print("ok: emit_footer self-test passed")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--config", type=Path, help="JSON config describing products, sites, etc.")
    p.add_argument("--out", type=Path)
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    if not (args.config and args.out):
        p.error("--config and --out are required unless --self-test")

    from neon_agent.provenance import (
        ExternalSourceRef,
        ProductRef,
        ProvenanceLogger,
        QCExclusion,
    )

    cfg = json.loads(args.config.read_text())
    logger = ProvenanceLogger()
    for p_ in cfg.get("products", []):
        logger.record_product(ProductRef(**p_))
    for e in cfg.get("external_sources", []):
        logger.record_external(ExternalSourceRef(**e))
    logger.record_sites(cfg.get("sites", []))
    tr = cfg.get("time_range", {})
    if tr:
        logger.record_time_range(tr["start"], tr["end"])
    for ex in cfg.get("qc_excluded", []):
        logger.record_exclusion(QCExclusion(**ex))
    for s in cfg.get("schemas_applied", []):
        logger.record_schema(s)
    for n in cfg.get("notes", []):
        logger.note(n)

    logger.emit_json(args.out, code_hash=cfg.get("code_hash"))
    print(f"wrote provenance to {args.out}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
