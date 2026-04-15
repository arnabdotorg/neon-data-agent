"""CRS helpers — refuse to guess, reproject explicitly."""

from __future__ import annotations

import pandas as pd
import pytest
from pyproj import CRS

from neon_agent.crs import CONUS_ALBERS, WGS84, align, to_geodataframe


def test_to_geodataframe_sets_crs():
    df = pd.DataFrame({"decimalLatitude": [42.5], "decimalLongitude": [-72.2]})
    gdf = to_geodataframe(df)
    assert gdf.crs is not None
    assert CRS.from_user_input(gdf.crs) == WGS84


def test_align_refuses_layer_without_crs():
    df = pd.DataFrame({"decimalLatitude": [42.5], "decimalLongitude": [-72.2]})
    gdf = to_geodataframe(df)
    # Clone without CRS.
    no_crs = gdf.copy()
    no_crs.crs = None
    with pytest.raises(ValueError, match="no CRS"):
        align(gdf, no_crs, to=WGS84)


def test_align_reprojects_to_target():
    df = pd.DataFrame({"decimalLatitude": [42.5], "decimalLongitude": [-72.2]})
    gdf = to_geodataframe(df)
    (out,) = align(gdf, to=CONUS_ALBERS)
    assert CRS.from_user_input(out.crs) == CONUS_ALBERS
    assert out.geometry.iloc[0].x != gdf.geometry.iloc[0].x  # reprojected, not WGS84 anymore
