---
name: cross-repo-federation
description: Fetch external datasets (Daymet, MODIS/Landsat via Google Earth Engine, GBIF, USGS NWIS, Ameriflux, BOLD, DataONE) and return them in NEON-compatible shape for downstream fusion. Handles per-source auth, units, CRS, and citation strings. Use whenever the analysis needs non-NEON data.
---

# Cross-Repository Federation

The NEON agent is only as good as its ability to fuse NEON with the world. This skill owns the adapters to external repositories: fetch, normalize, attribute, and hand off to `spatiotemporal-join-planner`.

## When to use

- The analysis requires climate data (Daymet), satellite indices (MODIS/Landsat), species occurrences (GBIF), hydrology (USGS NWIS), flux ecosystem context (Ameriflux), DNA barcodes (BOLD), or other repositories.
- A coverage-planner report shows the NEON-only answer is incomplete.

## Preconditions

- A site set with coordinates (from `repository-cartography`).
- A time window (from `coverage-planner`).
- An explicit choice of external source.

## Workflow

1. Pick the right adapter from `references/external_repos.md`.
2. Call the adapter script to fetch data in a NEON-shaped dataframe: columns are `siteID`, `date`, and the source's values.
3. Validate units and CRS (most adapters emit WGS84 + SI units).
4. Record the source in the `ProvenanceLogger` as an `ExternalSourceRef` with name, URL, citation, and version.
5. Hand off to `spatiotemporal-join-planner`.

## Scripts

- `scripts/daymet_adapter.py` — ORNL DAAC Daymet v4 daily climate.
- `scripts/usgs_nwis_adapter.py` — USGS National Water Information System.
- `scripts/gbif_adapter.py` — GBIF occurrence records for sanity-checking NEON taxa.
- `scripts/modis_adapter.py` — MODIS NDVI/EVI via Google Earth Engine.

## References

- `references/external_repos.md` — the adapter catalog with auth requirements and citation strings.
- `references/units_and_crs.md` — expected shape for each source.

## Failure modes

- **Auth missing for an adapter.** Raise with a clear setup instruction.
- **Site coordinates out of source's domain** (e.g. Daymet is North America only). Raise and surface the issue.
- **Version drift** (source updates its schema). Adapters are pinned by version in the catalog; on schema mismatch, raise rather than guess.

## Handoff

→ `spatiotemporal-join-planner` (always)
→ `schema-validation` (on the fused output)
