"""Ruthless CRS handling.

The Spatiotemporal Integrity directive says: coordinates without a CRS are
a bug, not data. Every geospatial operation in the skills repository goes
through these helpers so CRS is always explicit and always aligned before
a join.
"""

from __future__ import annotations

import logging
from typing import Any

import geopandas as gpd
import pandas as pd
from pyproj import CRS

log = logging.getLogger(__name__)

WGS84 = CRS.from_epsg(4326)
CONUS_ALBERS = CRS.from_epsg(5070)   # for area-weighted NEON-scale ops


def to_geodataframe(
    df: pd.DataFrame,
    *,
    lat_col: str = "decimalLatitude",
    lon_col: str = "decimalLongitude",
    source_crs: Any = WGS84,
) -> gpd.GeoDataFrame:
    """Lift a plain dataframe into a GeoDataFrame with an explicit CRS."""
    if lat_col not in df.columns or lon_col not in df.columns:
        raise KeyError(f"dataframe is missing {lat_col!r} / {lon_col!r}")
    gdf = gpd.GeoDataFrame(
        df.copy(),
        geometry=gpd.points_from_xy(df[lon_col], df[lat_col]),
        crs=CRS.from_user_input(source_crs),
    )
    return gdf


def align(*layers: gpd.GeoDataFrame, to: Any = WGS84) -> list[gpd.GeoDataFrame]:
    """Return copies of the inputs, all reprojected to the same CRS.

    Raises if any layer has no CRS — no silent assumptions.
    """
    target = CRS.from_user_input(to)
    out: list[gpd.GeoDataFrame] = []
    for i, layer in enumerate(layers):
        if layer.crs is None:
            raise ValueError(f"layer {i} has no CRS — refusing to guess")
        if CRS.from_user_input(layer.crs) == target:
            out.append(layer.copy())
        else:
            log.info("reprojecting layer %d: %s -> %s", i, layer.crs, target)
            out.append(layer.to_crs(target))
    return out


def ensure_in_wgs84_bounds(gdf: gpd.GeoDataFrame) -> None:
    """Sanity-check: every point must be within the WGS84 bounding box."""
    if gdf.crs is None:
        raise ValueError("GeoDataFrame has no CRS")
    gdf_wgs = gdf.to_crs(WGS84)
    bad = gdf_wgs[
        (gdf_wgs.geometry.x < -180)
        | (gdf_wgs.geometry.x > 180)
        | (gdf_wgs.geometry.y < -90)
        | (gdf_wgs.geometry.y > 90)
    ]
    if not bad.empty:
        raise ValueError(f"{len(bad)} points fall outside the WGS84 bounding box")
