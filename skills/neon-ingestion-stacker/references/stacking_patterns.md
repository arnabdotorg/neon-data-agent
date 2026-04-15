# Canonical Stacking Patterns

Copied (with attribution) from NEON's own tutorials so the agent can reuse validated workflows instead of reinventing them.

## Basic stack

```python
from neon_agent.stacking import load_by_product

result = load_by_product(
    product_id="DP1.10022.001",       # Ground beetles
    sites=["HARV"],
    start_date="2018-01",             # YYYY-MM
    end_date="2022-12",
    release="RELEASE-2026",
)
beetles = result.tables["bet_fielddata"]          # bout × plot × taxon
variables = result.variables                       # column descriptors
print(result.citation)
```

## Stacking multiple sites

```python
result = load_by_product(
    product_id="DP1.00094.001",       # Soil water content
    sites=["HARV", "BART", "SCBI"],
    start_date="2020-01",
    end_date="2020-12",
    release="RELEASE-2026",
)
```

## Including provisional data (rare, explicit)

```python
result = load_by_product(
    product_id="DP1.10022.001",
    sites=["HARV"],
    start_date="2023-06",
    end_date="2024-05",
    include_provisional=True,         # must be explicit
    release="RELEASE-2026",
)
```

Whenever `include_provisional=True`, the `ProvenanceLogger` must record the decision; the Skeptic will flag it in the final report.

## Sensor products (large)

Sensor products at 1-minute cadence are large. Use:

- `savepath` (set automatically to `NEON_CACHE_DIR`) so partial pulls persist across retries.
- Year-chunking: call `load_by_product` per-year in a loop, concatenate downstream.
- Consider `downloadPkg="basic"` where the science question tolerates it.

## After stacking

1. Coerce timestamps: `pd.to_datetime(...)` with `utc=True` for `*DateTime` fields.
2. Separate by `horizontalPosition` / `verticalPosition` before any aggregation.
3. Validate via the appropriate pandera schema in `src/neon_agent/schemas.py`.
4. Hand off to `qa-qc-guardian` for flag enforcement.
