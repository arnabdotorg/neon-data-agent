# Units and CRS by source

Every adapter emits a dataframe in the shape below. Skills downstream rely on this being consistent.

## Common columns

| Column | Type | Units | Notes |
|---|---|---|---|
| `siteID` | str | — | NEON 4-letter site code |
| `date` | Timestamp (UTC) | — | Daily sources use midnight UTC |
| `lat` | float | degrees | WGS84 (EPSG:4326) |
| `lon` | float | degrees | WGS84 (EPSG:4326) |

## Daymet columns

| Column | Units |
|---|---|
| `precip_mm` | mm/day |
| `tmin_c` | °C |
| `tmax_c` | °C |
| `vp_pa` | Pa |
| `srad_wm2` | W/m² |

## USGS NWIS columns

| Column | Units |
|---|---|
| `discharge_cfs` | cubic feet per second |
| `stage_ft` | feet |

Convert to SI in the analysis, not the adapter — preserve the raw units for traceability.

## MODIS NDVI

| Column | Units |
|---|---|
| `ndvi` | unitless (-1..1) |

## GBIF occurrences

| Column | Units |
|---|---|
| `decimalLatitude` | degrees WGS84 |
| `decimalLongitude` | degrees WGS84 |
| `coordinateUncertaintyInMeters` | meters |
| `eventDate` | timestamp |
