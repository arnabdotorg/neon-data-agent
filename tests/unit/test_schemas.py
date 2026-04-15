"""Schema contracts — hard gates must raise on the things they promise to catch."""

from __future__ import annotations

import pandas as pd
import pytest

from neon_agent.errors import ValidationError
from neon_agent.schemas import (
    BeetleBoutClean,
    DaymetLeadUpWindow,
    GeoAligned,
    NeonObservationBase,
    QAClean,
    enforce,
)


def _good_beetle_row() -> dict:
    return {
        "siteID": "HARV",
        "domainID": "D01",
        "plotID": "HARV_013",
        "collectDate": pd.Timestamp("2020-06-15"),
        "boutID": "HARV.2020.06.bout01",
        "taxonID": "CARAUR",
        "scientificName": "Carabus auratus",
        "individualCount": 3,
        "decimalLatitude": 42.5369,
        "decimalLongitude": -72.1727,
    }


def test_beetle_bout_clean_passes_valid_row():
    df = pd.DataFrame([_good_beetle_row()])
    out = enforce(BeetleBoutClean, df)
    assert len(out) == 1


def test_beetle_bout_clean_rejects_negative_count():
    row = _good_beetle_row()
    row["individualCount"] = -1
    df = pd.DataFrame([row])
    with pytest.raises(ValidationError) as ei:
        enforce(BeetleBoutClean, df)
    assert ei.value.schema == "BeetleBoutClean"


def test_beetle_bout_clean_rejects_bad_site_shape():
    row = _good_beetle_row()
    row["siteID"] = "harv"     # lowercase is not allowed
    df = pd.DataFrame([row])
    with pytest.raises(ValidationError):
        enforce(BeetleBoutClean, df)


def test_base_requires_domain():
    df = pd.DataFrame(
        [
            {
                "siteID": "HARV",
                "domainID": "XX",    # wrong shape
                "collectDate": pd.Timestamp("2020-06-15"),
            }
        ]
    )
    with pytest.raises(ValidationError):
        enforce(NeonObservationBase, df)


def test_qa_clean_rejects_nonzero_flag():
    df = pd.DataFrame([{"finalQF": 1}])
    with pytest.raises(ValidationError):
        enforce(QAClean, df)


def test_geo_aligned_rejects_out_of_bounds():
    df = pd.DataFrame(
        [
            {
                "decimalLatitude": 42.0,
                "decimalLongitude": 999.0,  # out of range
                "coordinateUncertainty": 10.0,
            }
        ]
    )
    with pytest.raises(ValidationError):
        enforce(GeoAligned, df)


def test_daymet_window_requires_positive_window_days():
    df = pd.DataFrame(
        [
            {
                "siteID": "HARV",
                "boutID": "HARV.2020.06.bout01",
                "window_days": 0,
                "window_end": pd.Timestamp("2020-06-15"),
                "precip_mm_sum": 10.0,
                "tmin_c_mean": 5.0,
                "tmax_c_mean": 20.0,
            }
        ]
    )
    with pytest.raises(ValidationError):
        enforce(DaymetLeadUpWindow, df)
