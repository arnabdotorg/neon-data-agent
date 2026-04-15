"""The reflection-loop diagnostic parser — typed errors in, Diagnosis out.

This test lives under tests/unit because the parser is pure logic. It is
imported from the skill's scripts directory via importlib.
"""

from __future__ import annotations

import importlib.util
from pathlib import Path

from neon_agent.errors import (
    CoverageError,
    ProvenanceError,
    QCError,
    ValidationError,
)


def _load_parser():
    path = (
        Path(__file__).resolve().parents[2]
        / "skills"
        / "ecological-hypothesis-evaluator"
        / "scripts"
        / "diagnostic_parser.py"
    )
    spec = importlib.util.spec_from_file_location("diagnostic_parser", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_validation_error_with_qa_column_is_ecological():
    parser = _load_parser()
    err = ValidationError(
        schema="BeetleBoutClean",
        failure_cases=[{"column": "finalQF", "failure_case": 1}],
        message="finalQF != 0",
    )
    d = parser.parse(err)
    assert d.kind == "ecological"
    assert d.suggested_route == "qa-qc-guardian"


def test_validation_error_with_data_column_is_mathematical():
    parser = _load_parser()
    err = ValidationError(
        schema="DaymetLeadUpWindow",
        failure_cases=[{"column": "precip_mm_sum", "failure_case": -1}],
        message="negative precip",
    )
    d = parser.parse(err)
    assert d.kind == "mathematical"


def test_qc_error_all_rows_classified_as_coverage():
    parser = _load_parser()
    err = QCError(
        product_id="DP1.10022.001",
        flag_column="any",
        excluded_count=500,
        reason="all rows failed QA",
    )
    d = parser.parse(err)
    assert d.kind == "coverage"


def test_coverage_error_routes_back_to_planner():
    parser = _load_parser()
    err = CoverageError(
        products=["DP1.10022.001"],
        sites=["HARV"],
        time_range=("2018-01", "2018-02"),
        detail="window too short",
    )
    d = parser.parse(err)
    assert d.suggested_route == "coverage-planner"


def test_provenance_error_is_reproducibility():
    parser = _load_parser()
    err = ProvenanceError(missing_fields=["products", "sites"])
    d = parser.parse(err)
    assert d.kind == "reproducibility"
    assert "products" in d.details["missing_fields"]


def test_generic_exception_terminates():
    parser = _load_parser()
    d = parser.parse(RuntimeError("mystery"))
    assert d.kind == "unknown"
    assert d.suggested_route == "terminate"
