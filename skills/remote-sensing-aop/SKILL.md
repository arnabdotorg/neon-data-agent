---
name: remote-sensing-aop
description: Handle NEON's Airborne Observation Platform (AOP) products — hyperspectral HDF5 cubes, GeoTIFF canopy height / DEM / DTM, LiDAR point clouds. Uses xarray/rioxarray/rasterio and pushes down to Google Earth Engine when the AOI is too big to move locally. Use whenever the agent needs AOP data.
---

# Remote Sensing (AOP)

AOP products (`DP3.30*`) are the most bandwidth-expensive things NEON publishes. The agent must be thoughtful about when to download locally vs when to push computation to the cloud.

## When to use

- The user asks about canopy height, hyperspectral reflectance, RGB imagery, DEM/DTM, or LiDAR-derived structure.
- `product-discovery` returns an AOP product (`DP3.30*`).
- An analysis needs plot-level pixel summaries from an AOP raster or cube.

## Preconditions

- An AOP product ID (`DP3.30015.001`, `DP3.30006.001`, etc.)
- A target set of NEON plots or a bounding box
- A target year (AOP is annual per site, not continuous)

## Workflow

1. Check the product's flight campaign availability via `neon-api-client`. AOP is *not* guaranteed annual; some sites are skipped in some years.
2. Decide the strategy with `scripts/choose_strategy.py`:
   - **Local download** via `neonutilities.by_tile_aop` when the AOI is small (a single plot or a few tiles).
   - **GEE push-down** via `scripts/gee_pushdown.py` when the AOI spans many plots, multiple sites, or a full site footprint.
3. For local pulls, open rasters with `rioxarray.open_rasterio` and HDF5 cubes with `h5py` + `xarray`.
4. Extract per-plot summaries with `scripts/extract_plot_pixels.py`.
5. Record the flight campaign date, product DOI, and CRS in the `ProvenanceLogger`.

## Scripts

- `scripts/choose_strategy.py` — pick local vs GEE.
- `scripts/extract_plot_pixels.py` — plot-level zonal statistics from a raster.
- `scripts/gee_pushdown.py` — push an AOI to Google Earth Engine for Landsat/MODIS-scale work.

## References

- `references/aop_products.md` — canonical list of AOP products with formats and grains.
- `references/gee_vs_local.md` — decision rules for the two strategies.

## Failure modes

- **No flight for requested year.** Return the closest available campaign with a warning; do not silently substitute.
- **Product is HDF5 but caller expected raster.** Raise — hyperspectral cubes are not GeoTIFFs.
- **Out-of-memory.** Fall back to Dask + `rioxarray` chunked reads.

## Handoff

→ `schema-validation` (for any tabular summary derived from rasters)
→ `spatiotemporal-join-planner` (when fusing AOP with other products)
