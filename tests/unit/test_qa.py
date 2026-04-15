"""Shared QA audit helper — the Skeptic's first bookkeeping pass."""

from __future__ import annotations

import pandas as pd

from neon_agent.qa import audit


def test_audit_handles_default_flag_set():
    df = pd.DataFrame(
        {
            "siteID": ["HARV", "HARV", "BART"],
            "finalQF": [0, 1, 0],
            "sciRvwQF": [0, 0, 1],
            "validCalF": [1, 1, 1],
            "value": [1.0, 2.0, 3.0],
        }
    )
    a, excluded, clean = audit(df)
    assert a.total_rows == 3
    assert a.excluded_rows == 2
    assert len(clean) == 1
    # Both flag columns contributed.
    assert a.per_flag_counts["finalQF"] == 1
    assert a.per_flag_counts["sciRvwQF"] == 1


def test_audit_with_no_flag_columns_is_a_noop():
    df = pd.DataFrame({"siteID": ["HARV"], "value": [1.0]})
    a, excluded, clean = audit(df)
    assert a.excluded_rows == 0
    assert len(clean) == 1
    assert len(excluded) == 0


def test_audit_validcalf_semantics():
    df = pd.DataFrame(
        {
            "siteID": ["HARV", "HARV"],
            "validCalF": [1, 0],
            "value": [1.0, 2.0],
        }
    )
    a, excluded, clean = audit(df)
    assert a.excluded_rows == 1
    assert excluded.iloc[0]["value"] == 2.0
