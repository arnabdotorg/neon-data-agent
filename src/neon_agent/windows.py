"""Temporal window helpers for spatiotemporal fusion.

NEON biological data typically arrives as discrete "bouts" — short
sampling windows on specific dates. External environmental data (Daymet,
flux towers, sensor streams) is near-continuous. Row-level joining is
almost always wrong; the right pattern is to aggregate the continuous
source into **lead-up windows** keyed to each bout.

Example: for each beetle bout at HARV, sum the Daymet daily precipitation
over the 30 days ending on the bout's ``collectDate``.
"""

from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class LeadUpSpec:
    window_days: int
    end_date_col: str = "collectDate"
    key_cols: tuple[str, ...] = ("siteID", "boutID")


def build_lead_up_windows(
    bouts: pd.DataFrame,
    daily: pd.DataFrame,
    *,
    spec: LeadUpSpec,
    site_col: str = "siteID",
    date_col: str = "date",
    value_cols: dict[str, str] | None = None,
) -> pd.DataFrame:
    """Aggregate a daily series into per-bout lead-up windows.

    Parameters
    ----------
    bouts
        DataFrame with at least ``spec.key_cols`` and ``spec.end_date_col``.
        Each row defines one bout and becomes one output row.
    daily
        Long-format daily data with columns ``site_col``, ``date_col``, and
        whatever value columns are specified in ``value_cols``.
    spec
        The window specification (length + which column defines the window
        end + which columns identify a bout).
    value_cols
        Mapping of ``source_col -> aggregation``. Supported aggregations:
        ``"sum"``, ``"mean"``, ``"min"``, ``"max"``. Defaults to summing a
        ``"precip_mm"`` column, which is the 80% case.

    Returns
    -------
    DataFrame
        One row per bout, carrying the key columns plus the aggregated
        columns, plus ``window_days`` and ``window_end`` for provenance.
    """
    if value_cols is None:
        value_cols = {"precip_mm": "sum"}

    agg_funcs = {"sum": np.sum, "mean": np.mean, "min": np.min, "max": np.max}
    for col, how in value_cols.items():
        if how not in agg_funcs:
            raise ValueError(f"unsupported aggregation {how!r} for {col}")

    bouts = bouts.copy()
    bouts[spec.end_date_col] = pd.to_datetime(bouts[spec.end_date_col])
    daily = daily.copy()
    daily[date_col] = pd.to_datetime(daily[date_col])

    daily_by_site = {
        site: frame.sort_values(date_col).set_index(date_col)
        for site, frame in daily.groupby(site_col)
    }

    rows: list[dict[str, object]] = []
    offset = pd.Timedelta(days=spec.window_days - 1)
    for _, bout in bouts.iterrows():
        site = bout[site_col]
        end = bout[spec.end_date_col]
        start = end - offset
        source = daily_by_site.get(site)
        row: dict[str, object] = {k: bout[k] for k in spec.key_cols}
        row["window_days"] = spec.window_days
        row["window_end"] = end
        if source is None or source.empty:
            for out_col in value_cols:
                row[_out_name(out_col, value_cols[out_col])] = np.nan
            rows.append(row)
            continue
        sl = source.loc[start:end]
        for src_col, how in value_cols.items():
            row[_out_name(src_col, how)] = (
                agg_funcs[how](sl[src_col].to_numpy()) if not sl.empty else np.nan
            )
        rows.append(row)

    return pd.DataFrame(rows)


def _out_name(src_col: str, how: str) -> str:
    suffix = {"sum": "sum", "mean": "mean", "min": "min", "max": "max"}[how]
    return f"{src_col}_{suffix}"
