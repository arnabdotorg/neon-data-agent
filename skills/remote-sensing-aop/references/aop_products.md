# AOP Products

The Airborne Observation Platform publishes a small number of high-value Level-3 products at per-site annual cadence (where funded).

| Product ID | Name | Format | Grain | Typical use |
|---|---|---|---|---|
| `DP3.30015.001` | Ecosystem structure (CHM) | GeoTIFF | 1 m | Canopy height above ground |
| `DP3.30024.001` | Elevation (DEM/DTM) | GeoTIFF | 1 m | Terrain, hillshade, derivative slopes |
| `DP3.30006.001` | Surface directional reflectance (hyperspectral) | HDF5 | 1 m × 426 bands | Species mapping, chemistry, stress |
| `DP3.30010.001` | High-resolution RGB camera imagery | GeoTIFF | 10 cm | Visual interpretation, validation |
| `DP3.30025.001` | Slope and aspect | GeoTIFF | 1 m | Topographic covariates |
| `DP3.30026.001` | Vegetation indices | GeoTIFF | 1 m | NDVI, EVI, and friends |

## Availability

- AOP surveys are planned annually per terrestrial site but are weather- and budget-dependent. Some sites have gaps.
- Per-site availability is discoverable via `neon-api-client.get_product(productCode)`; the `siteCodes[*].availableMonths` list is populated with the flight campaign year.

## Cautions

- **Hyperspectral cubes are HDF5, not GeoTIFF.** Do not try to open them with `rioxarray` — use `h5py` + `xarray` with NEON's hyperspectral helpers.
- **CHM has no-data values encoded as -9999.** Mask these before any statistics.
- **Flight lines overlap.** The L3 products mosaic them; use the L3 products unless you truly need L1 per-flightline data.
- **CRS is per-site UTM.** Always reproject explicitly before comparing across sites — do not assume WGS84.
