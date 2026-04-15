# CRS Rules

Coordinates without an explicit CRS are a bug, not data. The agent never guesses.

## The contract

1. Every GeoDataFrame must have `.crs` set before any operation.
2. Before joining, reproject every layer to a shared target CRS with `neon_agent.crs.align(*layers, to=target)`.
3. For continent-wide area-weighted work, use `EPSG:5070` (CONUS Albers equal-area) as the target.
4. For point queries and external API compatibility, use `EPSG:4326` (WGS84) as the target.
5. Always record the final CRS in the `ProvenanceLogger`.

## NEON-specific gotchas

- **AOP rasters ship in per-site UTM.** Never assume a shared CRS across AOP products at different sites. Reproject explicitly.
- **NEON tabular lat/lon is WGS84.** Safe default.
- **GBIF occurrence records** sometimes ship with a declared CRS of EPSG:4326 but with projected coordinates due to upstream errors. Validate via `crs.ensure_in_wgs84_bounds(...)` before trusting.

## Spatial precision

- Always respect `coordinateUncertainty` where present. A bout recorded at 30 m accuracy should not be joined to a 1 m raster pixel.
- Area-weighted statistics belong in an equal-area CRS, not in WGS84.

## What the agent should refuse

- Refuse to operate on a layer without a CRS.
- Refuse to merge layers that have been silently reprojected.
- Refuse to report a spatial statistic computed in a projection where it is mathematically incoherent (area in WGS84, distance in lat/lon, etc.).
