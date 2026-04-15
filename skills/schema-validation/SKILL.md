---
name: schema-validation
description: Enforce pandera schema contracts between data ingestion and analysis. This is the Skeptic's primary hard gate — a missing column, bad CRS, or a non-zero finalQF raises ValidationError, which the agent must reason about and cannot silently pass. Use after every ingestion and before every join.
---

# Schema Validation

The Strict QA/QC and Spatiotemporal Integrity directives meet in this skill. It wraps `src/neon_agent/schemas.py`, which defines the contracts every dataframe must satisfy before the Ecologist touches it.

## When to use

- Immediately after `neon-ingestion-stacker` returns.
- After `cross-repo-federation` produces an external dataframe.
- After `spatiotemporal-join-planner` produces a fused dataframe — revalidate the joined contract.
- Before `statistical-workflows` runs any model.

## Preconditions

- A pandas DataFrame.
- The name of the schema to enforce (or enough context to pick one).

## Workflow

1. Choose the right schema:
   - `NeonObservationBase` — minimum shape for any NEON tabular observation.
   - `QAClean` — enforces `finalQF == 0` (after `qa-qc-guardian` has run).
   - `GeoAligned` — enforces latitude/longitude and uncertainty columns are sane.
   - Product-specific: `BeetleBoutClean`, `DaymetLeadUpWindow`, etc.
2. Call `enforce(schema, df)` from `neon_agent.schemas`.
3. On success, the coerced dataframe is returned — **bind it back**: `df = enforce(Schema, df)`.
4. On failure, `ValidationError` is raised with:
   - `schema` — the schema name
   - `failure_cases` — a list of per-row failure records
   - `message` — the pandera error text
5. Register the schema in the `ProvenanceLogger` via `record_schema(...)`.

## Scripts

- `scripts/validate.py` — CLI that enforces a schema against a parquet file.
- `scripts/list_schemas.py` — enumerate the schemas available in `neon_agent.schemas`.

## References

- `references/contract_catalog.md` — every schema, what it asserts, and when to use it.
- `references/writing_new_schemas.md` — how to add a product-specific schema.

## Failure modes

- **`ValidationError`**: the agent must report what failed, not suppress it. Typical recovery is to go back to `qa-qc-guardian` or `metadata-interpretation`.
- **Schema not found**: surface as an error, do not fall back to a weaker schema silently.

## Handoff

→ back to `qa-qc-guardian` if a QA column fails
→ back to `metadata-interpretation` if a column type/shape is wrong
→ forward to `spatiotemporal-join-planner` if the frame validates
