"""ProvenanceLogger — the Reproducibility directive is not optional."""

from __future__ import annotations

import pytest

from neon_agent.errors import ProvenanceError
from neon_agent.provenance import (
    ExternalSourceRef,
    ProductRef,
    ProvenanceLogger,
    QCExclusion,
)


def _populated() -> ProvenanceLogger:
    log = ProvenanceLogger()
    log.record_product(
        ProductRef(
            product_id="DP1.10022.001",
            doi="10.48443/xxx",
            release="RELEASE-2026",
            attribution="NEON ... CC BY 4.0",
        )
    )
    log.record_sites(["HARV"])
    log.record_time_range("2018-01-01", "2022-12-31")
    log.record_schema("BeetleBoutClean")
    return log


def test_emit_requires_products():
    log = ProvenanceLogger()
    log.record_sites(["HARV"])
    log.record_time_range("2018-01-01", "2022-12-31")
    log.record_schema("Whatever")
    with pytest.raises(ProvenanceError) as ei:
        log.emit()
    assert "products" in ei.value.missing_fields


def test_emit_requires_time_range():
    log = ProvenanceLogger()
    log.record_product(
        ProductRef(product_id="DP1.10022.001", doi="", release="RELEASE-2026", attribution="")
    )
    log.record_sites(["HARV"])
    log.record_schema("X")
    with pytest.raises(ProvenanceError) as ei:
        log.emit()
    assert "time_range" in ei.value.missing_fields


def test_emit_happy_path():
    log = _populated()
    log.record_exclusion(
        QCExclusion(
            product_id="DP1.10022.001",
            flag_column="sampleCondition",
            reason="sampleCondition != OK",
            excluded_count=10,
            total_count=100,
        )
    )
    log.record_external(
        ExternalSourceRef(
            name="Daymet v4",
            url="https://daymet.ornl.gov/",
            citation="Thornton et al. (2022)",
            version="v4",
        )
    )
    footer = log.emit(code_hash="sha256:abc")
    assert footer["release_set"] == ["RELEASE-2026"]
    assert footer["qc_excluded_total"] == 10
    assert footer["code_hash"] == "sha256:abc"
    assert footer["sites"] == ["HARV"]
    assert any("Daymet" in e["name"] for e in footer["external_sources"])


def test_deduplicates_products():
    log = _populated()
    log.record_product(
        ProductRef(
            product_id="DP1.10022.001",
            doi="10.48443/yyy",
            release="RELEASE-2026",
            attribution="...",
        )
    )
    footer = log.emit(code_hash="sha256:abc")
    assert len(footer["products"]) == 1
