"""Turn a typed NeonAgentError into a normalized Diagnosis dict.

The key design choice: this parser does NOT read tracebacks. It operates
on the structured dataclasses in ``neon_agent.errors``, so failures are
reasoned about as data rather than unstructured text. If the evaluator
ever sees a plain Exception, it wraps it into a ``Diagnosis(kind='unknown')``
and terminates the loop — guessing is not allowed.

Usage:
    python skills/ecological-hypothesis-evaluator/scripts/diagnostic_parser.py --self-test
"""

from __future__ import annotations

import argparse
import json
import sys
from dataclasses import asdict, dataclass
from typing import Any


@dataclass
class Diagnosis:
    kind: str                  # "mathematical" | "ecological" | "coverage" | "reproducibility" | "unknown"
    error_class: str
    source_skill: str
    summary: str
    suggested_route: str
    details: dict[str, Any]


def parse(err: Exception) -> Diagnosis:
    from neon_agent.errors import (
        CoverageError,
        NeonAgentError,
        ProvenanceError,
        QCError,
        ValidationError,
    )

    if isinstance(err, ValidationError):
        qa_col = any(
            fc.get("column", "") in {"finalQF", "sciRvwQF", "validCalF"}
            for fc in (err.failure_cases or [])
        )
        return Diagnosis(
            kind="ecological" if qa_col else "mathematical",
            error_class="ValidationError",
            source_skill="schema-validation",
            summary=f"pandera gate failed on {err.schema}",
            suggested_route="qa-qc-guardian" if qa_col else "metadata-interpretation",
            details={"schema": err.schema, "cases": err.failure_cases[:10]},
        )

    if isinstance(err, QCError):
        kind = "coverage" if err.excluded_count > 0 and err.reason.startswith("all rows") else "ecological"
        return Diagnosis(
            kind=kind,
            error_class="QCError",
            source_skill="qa-qc-guardian",
            summary=err.reason,
            suggested_route="metadata-interpretation",
            details={
                "product_id": err.product_id,
                "flag_column": err.flag_column,
                "excluded_count": err.excluded_count,
            },
        )

    if isinstance(err, CoverageError):
        return Diagnosis(
            kind="coverage",
            error_class="CoverageError",
            source_skill="coverage-planner",
            summary=err.detail,
            suggested_route="coverage-planner",
            details={
                "products": err.products,
                "sites": err.sites,
                "time_range": list(err.time_range),
            },
        )

    if isinstance(err, ProvenanceError):
        return Diagnosis(
            kind="reproducibility",
            error_class="ProvenanceError",
            source_skill="provenance-reporter",
            summary=f"missing required fields: {err.missing_fields}",
            suggested_route="upstream-of-missing-field",
            details={"missing_fields": err.missing_fields},
        )

    if isinstance(err, NeonAgentError):
        return Diagnosis(
            kind="unknown",
            error_class=err.__class__.__name__,
            source_skill="unknown",
            summary=str(err),
            suggested_route="terminate",
            details={},
        )

    return Diagnosis(
        kind="unknown",
        error_class=err.__class__.__name__,
        source_skill="unknown",
        summary=str(err)[:300],
        suggested_route="terminate",
        details={},
    )


def _self_test() -> int:
    from neon_agent.errors import (
        CoverageError,
        ProvenanceError,
        QCError,
        ValidationError,
    )

    ve = ValidationError(schema="BeetleBoutClean", failure_cases=[{"column": "finalQF", "failure_case": 1}], message="nope")
    d = parse(ve)
    assert d.kind == "ecological"
    assert d.suggested_route == "qa-qc-guardian"

    ve2 = ValidationError(schema="DaymetLeadUpWindow", failure_cases=[{"column": "precip_mm_sum", "failure_case": -1}], message="nope")
    d2 = parse(ve2)
    assert d2.kind == "mathematical"
    assert d2.suggested_route == "metadata-interpretation"

    qc = QCError(product_id="DP1.10022.001", flag_column="any", excluded_count=500, reason="all rows failed QA")
    d3 = parse(qc)
    assert d3.kind == "coverage"

    cov = CoverageError(products=["DP1.10022.001"], sites=["HARV"], time_range=("2018-01", "2018-02"), detail="too short")
    d4 = parse(cov)
    assert d4.kind == "coverage"
    assert d4.suggested_route == "coverage-planner"

    pe = ProvenanceError(missing_fields=["products", "sites"])
    d5 = parse(pe)
    assert d5.kind == "reproducibility"

    d6 = parse(RuntimeError("mystery"))
    assert d6.kind == "unknown"
    assert d6.suggested_route == "terminate"

    print("ok: diagnostic_parser handles all 5 error classes")
    return 0


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--self-test", action="store_true")
    args = p.parse_args(argv)

    if args.self_test:
        return _self_test()

    print("This script is invoked programmatically with a typed NeonAgentError.", file=sys.stderr)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
