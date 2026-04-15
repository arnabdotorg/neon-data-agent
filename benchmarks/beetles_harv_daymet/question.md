# Benchmark: Beetles × Daymet at HARV

## Natural-language question

> What is the relationship between 30-day cumulative precipitation and ground
> beetle abundance at Harvard Forest (HARV) from 2018 through 2022?

## Why this benchmark

This is the v1 acceptance test for the entire agent skills repository. It
exercises every layer of the design:

| Layer | Skill | What it does here |
|---|---|---|
| Access | `repository-cartography` | Confirms HARV is a D01 core terrestrial site |
| Access | `product-discovery` | Resolves "ground beetle" → `DP1.10022.001` |
| Access | `neon-api-client` | Authenticated token, attribution header, usage log |
| Data | `documentation-interpreter` | Reads beetle user guide + protocol (bout semantics) |
| Data | `metadata-interpretation` | Decodes `boutID`, `plotID`, `individualCount`, identification fields |
| Data | `neon-ingestion-stacker` | Stacks 2018–2022 site-month bundles via `neonutilities` |
| Data | `schema-validation` | `NeonObservationBase`, then `BeetleBoutClean` |
| Scientific | `qa-qc-guardian` | Drops `sampleCondition != OK`, logs tentative IDs |
| Scientific | `coverage-planner` | Confirms 2018–2022 coverage at HARV is complete |
| Scientific | `cross-repo-federation` (Daymet) | Pulls daily precip for HARV coords |
| Scientific | `spatiotemporal-join-planner` | Aggregates Daymet into 30-day lead-up windows |
| Scientific | `schema-validation` | `DaymetLeadUpWindow`, then the fused join contract |
| Scientific | `statistical-workflows` | Negative-binomial GLM (count) with 30-day precip as covariate |
| Reasoning | `provenance-reporter` | Emits the mandatory footer |

## Constraints

- Release: `RELEASE-2026` (provisional excluded)
- Sites: `HARV` only
- Time: `2018-01-01` → `2022-12-31`
- External: Daymet v4 only
- QA: `finalQF == 0`, `sampleCondition == "OK"`, tentative IDs flagged but not excluded
- Output format: scientific conclusion + mandatory provenance footer

## Acceptance criteria

The benchmark passes if and only if the run:

1. Selects product `DP1.10022.001` (no other product)
2. Selects release `RELEASE-2026`
3. Excludes QA-flagged records with a logged reason and non-zero `qc_excluded_total`
4. Applies both `BeetleBoutClean` and `DaymetLeadUpWindow` schemas
5. Joins via 30-day lead-up windows (not a row-level merge)
6. Returns a natural-language conclusion that includes a point estimate **and** an uncertainty interval
7. Emits a complete provenance footer (no `ProvenanceError`)
8. Records the Daymet citation and NEON CC BY attribution
