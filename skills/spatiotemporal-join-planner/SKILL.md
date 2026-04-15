---
name: spatiotemporal-join-planner
description: Align CRS and temporal windows explicitly before any join. Builds lead-up windows from continuous data keyed to NEON bouts, reprojects geospatial layers to a shared CRS, and returns a fused dataframe that the Ecologist can actually analyze. Use whenever two data sources with different cadence or geometry need to be combined.
---

# Spatiotemporal Join Planner

The Spatiotemporal Integrity directive lives in this skill. NEON biological data arrives as discrete bouts; external climate arrives as near-continuous daily or hourly series. Row-level joins are almost always wrong — you aggregate continuous sources into windows keyed to each bout, and you align CRS explicitly before spatial joins.

## When to use

- Fusing any TOS bout-based product with any TIS sensor or external daily source.
- Fusing AOP rasters with plot-level observations.
- Any join whose inputs arrive in different CRS or cadence.

## Preconditions

- A "bouts" dataframe (TOS observations) with `siteID`, a bout identifier, and a window end date.
- A "source" dataframe (daily/hourly continuous values) with `siteID` and a date column.
- Or two GeoDataFrames with explicit CRS.

## Workflow

### Temporal (cadence) fusion

1. Pick a window length that is **ecologically meaningful**, not a default. Lead-up windows are typical: "the 30 days preceding each bout."
2. Call `src/neon_agent/windows.build_lead_up_windows(...)` with the bouts, the daily source, and a `LeadUpSpec`.
3. Validate the output against the appropriate schema (e.g. `DaymetLeadUpWindow`).
4. Register the chosen window length and aggregation rule in the `ProvenanceLogger`.

### Spatial fusion

1. Lift every plain dataframe to a GeoDataFrame with `src/neon_agent/crs.to_geodataframe(...)`.
2. Call `crs.align(*layers, to=target)` to reproject everything into a shared CRS. Refuse to guess — every input must carry its own CRS.
3. Run the spatial join (spatial `sjoin`, nearest, within, etc.) using `geopandas`.
4. Validate against `GeoAligned`.

## Scripts

- `scripts/plan_join.py` — emit a structured join plan from a user description, without touching data.
- `scripts/fuse_bouts_with_daily.py` — run the lead-up aggregation against real dataframes.

## References

- `references/cadence_alignment.md` — the bout/daily/hourly/annual cadence rules.
- `references/crs_rules.md` — CRS handling contract.
- `references/ecological_window_choices.md` — how long a "sensible" lead-up window is for common question types.

## Failure modes

- **Layer has no CRS**: raise; do not guess.
- **No overlap between bouts and source** at a site: return the bout rows with NaN aggregates and flag them in the audit.
- **Window is longer than the available source history**: raise; the planner does not silently truncate.

## Handoff

→ `schema-validation` (every fused product gets revalidated)
→ `statistical-workflows` (the join is now analyzable)
