"""QA/QC helpers shared by the qa-qc-guardian skill.

The audit logic is kept here so multiple skill scripts can import one
implementation instead of duplicating the flag-precedence rule.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

import pandas as pd

DEFAULT_FLAG_COLS: tuple[str, ...] = ("finalQF", "sciRvwQF", "validCalF")


@dataclass
class Audit:
    total_rows: int = 0
    excluded_rows: int = 0
    per_flag_counts: dict[str, int] = field(default_factory=dict)
    per_site_counts: dict[str, int] = field(default_factory=dict)


def audit(
    df: pd.DataFrame,
    flag_cols: tuple[str, ...] = DEFAULT_FLAG_COLS,
) -> tuple[Audit, pd.DataFrame, pd.DataFrame]:
    """Return (audit, excluded, clean) for a stacked NEON dataframe.

    The rule is:
        bad = (finalQF != 0) | (sciRvwQF != 0) | (validCalF == 0)

    Any flag columns not present in the frame are skipped (not all products
    carry all three). If none of the canonical flag columns are present,
    the caller must handle this explicitly — see `qa-qc-guardian`'s
    references for product-specific overrides.
    """
    a = Audit(total_rows=len(df))
    mask: Any = None
    for col in flag_cols:
        if col not in df.columns:
            continue
        if col == "validCalF":
            col_mask = df[col] == 0
        else:
            col_mask = df[col] != 0
        a.per_flag_counts[col] = int(col_mask.sum())
        mask = col_mask if mask is None else (mask | col_mask)

    if mask is None:
        return a, df.iloc[0:0], df

    excluded = df[mask]
    clean = df[~mask]
    a.excluded_rows = int(len(excluded))
    if "siteID" in excluded.columns:
        a.per_site_counts = excluded.groupby("siteID").size().to_dict()
    return a, excluded, clean
