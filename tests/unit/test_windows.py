"""Lead-up window aggregation — the ecologically correct bout join helper."""

from __future__ import annotations

import pandas as pd

from neon_agent.windows import LeadUpSpec, build_lead_up_windows


def test_30_day_sum_is_exactly_30():
    bouts = pd.DataFrame(
        {
            "siteID": ["HARV", "HARV"],
            "boutID": ["b1", "b2"],
            "collectDate": pd.to_datetime(["2020-06-15", "2020-07-15"]),
        }
    )
    daily = pd.DataFrame(
        {
            "siteID": ["HARV"] * 120,
            "date": pd.date_range("2020-04-01", periods=120, freq="D"),
            "precip_mm": [1.0] * 120,
        }
    )
    out = build_lead_up_windows(
        bouts,
        daily,
        spec=LeadUpSpec(window_days=30),
        value_cols={"precip_mm": "sum"},
    )
    assert list(out["precip_mm_sum"]) == [30.0, 30.0]
    assert set(out["boutID"]) == {"b1", "b2"}
    assert "window_days" in out.columns


def test_missing_site_returns_nan():
    bouts = pd.DataFrame(
        {
            "siteID": ["BART"],
            "boutID": ["b1"],
            "collectDate": pd.to_datetime(["2020-06-15"]),
        }
    )
    daily = pd.DataFrame(
        {
            "siteID": ["HARV"],
            "date": pd.to_datetime(["2020-06-01"]),
            "precip_mm": [5.0],
        }
    )
    out = build_lead_up_windows(
        bouts, daily, spec=LeadUpSpec(window_days=30), value_cols={"precip_mm": "sum"}
    )
    assert pd.isna(out["precip_mm_sum"].iloc[0])


def test_mean_aggregation():
    bouts = pd.DataFrame(
        {
            "siteID": ["HARV"],
            "boutID": ["b1"],
            "collectDate": pd.to_datetime(["2020-06-15"]),
        }
    )
    daily = pd.DataFrame(
        {
            "siteID": ["HARV"] * 30,
            "date": pd.date_range("2020-05-17", periods=30, freq="D"),
            "tmin_c": list(range(30)),
        }
    )
    out = build_lead_up_windows(
        bouts, daily, spec=LeadUpSpec(window_days=30), value_cols={"tmin_c": "mean"}
    )
    assert out["tmin_c_mean"].iloc[0] == sum(range(30)) / 30
