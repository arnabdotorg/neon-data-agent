# GEE push-down vs local download

AOP datasets are big. The wrong choice here is the difference between a 30-second analysis and a 3-day hangover.

## Decision rule

```
if (aoi spans many sites) OR (need > 1 year of flight campaigns) OR (tiles > 25):
    use GEE
elif (aoi is a handful of plots at one site in one year):
    local download
else:
    benchmark both on a small test and pick
```

## Why GEE wins for wide AOIs

- Zero data movement: the computation runs next to the pixels.
- Seamlessly integrates Landsat, MODIS, and AOP (via NEON's GEE collections) for federation.
- Handles reprojection and cloud masking as built-ins.
- Returns tabular summaries over millions of pixels in seconds.

## Why local wins for tiny AOIs

- No GEE auth required for quick ad-hoc work.
- Debugging is easier when the pixels are on disk.
- `rioxarray`/`rasterio` is more flexible for custom algorithms.

## Pitfalls

- **CRS mismatch.** GEE and local tools interpret CRS from the raster metadata. Always reproject explicitly to a known target CRS before area-weighted ops.
- **Nodata.** GEE masks nodata differently from `rasterio`. Don't assume means/sums match exactly.
- **Attribution.** Both paths require NEON attribution; GEE push-down must log the NEON product DOI in the `ProvenanceLogger` just like a local pull.
