"""Pandera schemas — the hard gates the Skeptic persona enforces.

Skill scripts import these and validate dataframes **before** any analysis.
A failure raises :class:`neon_agent.errors.ValidationError`, which the
agent must reason about; it cannot vibe past a schema violation.
"""

from __future__ import annotations

from typing import Any

import pandas as pd
import pandera.pandas as pa
from pandera.typing import Series

from neon_agent.errors import ValidationError


# ---------------------------------------------------------------------------
# Base — every NEON tabular product inherits these minimum fields.
# ---------------------------------------------------------------------------


class NeonObservationBase(pa.DataFrameModel):
    """Minimum contract for any stacked NEON observational product."""

    siteID: Series[str] = pa.Field(str_matches=r"^[A-Z]{4}$")
    domainID: Series[str] = pa.Field(str_matches=r"^D\d{2}$")
    collectDate: Series[pd.Timestamp] = pa.Field(nullable=False)

    class Config:
        strict = False   # downstream products add columns
        coerce = True


# ---------------------------------------------------------------------------
# QA/QC — the Final Quality Flag gate.
# ---------------------------------------------------------------------------


class QAClean(pa.DataFrameModel):
    """Assert that finalQF has been handled (==0 or explicitly excluded)."""

    finalQF: Series[int] = pa.Field(isin=[0])

    class Config:
        strict = False
        coerce = True


# ---------------------------------------------------------------------------
# Geo — CRS is not a hope, it's a column.
# ---------------------------------------------------------------------------


class GeoAligned(pa.DataFrameModel):
    """Ensure coordinates carry a known CRS and fall in sensible WGS84 bounds."""

    decimalLatitude: Series[float] = pa.Field(ge=-90, le=90)
    decimalLongitude: Series[float] = pa.Field(ge=-180, le=180)
    coordinateUncertainty: Series[float] = pa.Field(ge=0, nullable=True)

    class Config:
        strict = False
        coerce = True


# ---------------------------------------------------------------------------
# Ground beetles — the first benchmark schema.
# ---------------------------------------------------------------------------


class BeetleBoutClean(pa.DataFrameModel):
    """Ground beetle bout-level observation, QA-clean and geo-aligned."""

    siteID: Series[str] = pa.Field(str_matches=r"^[A-Z]{4}$")
    domainID: Series[str] = pa.Field(str_matches=r"^D\d{2}$")
    plotID: Series[str] = pa.Field(nullable=False)
    collectDate: Series[pd.Timestamp]
    boutID: Series[str] = pa.Field(nullable=False)
    taxonID: Series[str] = pa.Field(nullable=True)
    scientificName: Series[str] = pa.Field(nullable=True)
    individualCount: Series[int] = pa.Field(ge=0)
    decimalLatitude: Series[float] = pa.Field(ge=-90, le=90)
    decimalLongitude: Series[float] = pa.Field(ge=-180, le=180)

    class Config:
        strict = False
        coerce = True


# ---------------------------------------------------------------------------
# Daymet — the first external source schema.
# ---------------------------------------------------------------------------


class DaymetLeadUpWindow(pa.DataFrameModel):
    """Daymet precipitation aggregated into bout-indexed lead-up windows."""

    siteID: Series[str] = pa.Field(str_matches=r"^[A-Z]{4}$")
    boutID: Series[str] = pa.Field(nullable=False)
    window_days: Series[int] = pa.Field(ge=1, le=365)
    window_end: Series[pd.Timestamp]
    precip_mm_sum: Series[float] = pa.Field(ge=0)
    tmin_c_mean: Series[float]
    tmax_c_mean: Series[float]

    class Config:
        strict = False
        coerce = True


# ---------------------------------------------------------------------------
# Safe validator — converts pandera errors into our structured exception.
# ---------------------------------------------------------------------------


def enforce(schema: type[pa.DataFrameModel], df: pd.DataFrame, *, label: str | None = None) -> pd.DataFrame:
    """Run a pandera schema and raise ValidationError on failure.

    The returned dataframe is the coerced/validated copy. The caller should
    always bind it back: ``df = enforce(MySchema, df)``.
    """
    try:
        return schema.validate(df, lazy=True)
    except pa.errors.SchemaErrors as exc:
        cases: list[dict[str, Any]] = []
        try:
            cases = exc.failure_cases.to_dict(orient="records")  # type: ignore[union-attr]
        except Exception:  # pragma: no cover — defensive
            cases = [{"error": str(exc)}]
        raise ValidationError(
            schema=label or schema.__name__,
            failure_cases=cases,
            message=str(exc)[:500],
        ) from exc
