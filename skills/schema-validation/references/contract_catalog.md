# Schema Contract Catalog

Every schema the agent can enforce, with its preconditions and failure implications. All live in `src/neon_agent/schemas.py`.

## `NeonObservationBase`

Minimum shape any NEON tabular product must satisfy after stacking.

- `siteID` — 4-letter uppercase
- `domainID` — `Dnn`
- `collectDate` — pandas Timestamp, not null

**When to use**: immediately after `neon-ingestion-stacker`, regardless of product.

## `QAClean`

Asserts `finalQF == 0`. Apply **after** `qa-qc-guardian` has filtered and logged excluded rows, not before.

**When to use**: between `qa-qc-guardian` and the first analysis.

## `GeoAligned`

Asserts coordinates are within WGS84 bounds and `coordinateUncertainty` is non-negative.

**When to use**: before any geospatial join, after `crs.to_geodataframe(...)`.

## `BeetleBoutClean`

Product-specific contract for `DP1.10022.001`. Adds `plotID`, `boutID`, `taxonID`, `scientificName`, `individualCount` on top of the base. First benchmark uses this.

## `DaymetLeadUpWindow`

External-source contract for Daymet daily values aggregated to bout-keyed lead-up windows.

- `siteID` + `boutID` — bout keys
- `window_days`, `window_end` — window metadata (provenance)
- `precip_mm_sum`, `tmin_c_mean`, `tmax_c_mean` — aggregated values

**When to use**: after `spatiotemporal-join-planner` produces the Daymet windows.

## Failure policy

Every schema failure raises `ValidationError`. The agent must not catch-and-continue. The expected recovery is to route back to whichever skill produced the bad data and fix the upstream issue.
