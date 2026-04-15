# RELEASE-2026 Summary

RELEASE-2026 is the default release for agent analyses unless the user explicitly asks for a different release.

## Scope

- **169 data products** annotated by **136 DOIs**
- Temporal coverage varies by system:
  - TIS: historical through the release cutoff
  - TOS: through the latest fully QA-reviewed bout
  - AIS/AOS: through the latest QA-reviewed period
  - AOP: through the most recent processed flight campaign
- Provisional data is **excluded by default**. The agent must pass `include_provisional=True` to include it, and `provenance-reporter` must record that choice.

## Excluded or deprecated products

Some products are excluded from RELEASE-2026 due to quality holds, discontinuation, or methodology revision. The authoritative list lives at the NEON Data Notifications page and on the release manifest itself. `documentation-interpreter` should be called to fetch the current exclusion list when the agent is uncertain.

## Attribution

Every product derived from RELEASE-2026 must carry:

> NEON (National Ecological Observatory Network). <Product name> (<Product ID>), RELEASE-2026. Dataset accessed from https://data.neonscience.org on <date> and used under CC BY 4.0.

`provenance-reporter` constructs this automatically from the `ProductRef` objects accumulated in the `ProvenanceLogger`.

## The June 2026 transition

Starting June 2026, NEON data downloads require an authenticated account, and the data license moves from CC0 to CC BY 4.0. The agent already operates under CC BY attribution rules and routes all network access through `neon-api-client`, which reads the `NEON_TOKEN` environment variable. Anonymous downloads continue to work until the cutover; after that, a missing token is a fatal error.

## Benchmarks against this release

| Benchmark | Products | Sites | Time range |
|---|---|---|---|
| `beetles_harv_daymet` | DP1.10022.001 (Ground beetles) + Daymet v4 | HARV | 2018-01-01 / 2022-12-31 |
