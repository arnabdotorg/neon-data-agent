# Large Pull Strategy

Some NEON products cannot comfortably be stacked in one call — AOP raster products, multi-year 1-minute sensor streams, or continent-wide multi-site pulls. The agent should recognize these and chunk.

## Warning signs

- Any 1-min cadence product over multiple years across more than 3 sites.
- Any AOP raster product (`DP3.30*`). Route these to `remote-sensing-aop` instead.
- Any product where the first progress estimate from `neonutilities` exceeds a few GB.

## Chunking recipes

### Year-chunking

```python
import pandas as pd
from neon_agent.stacking import load_by_product

tables = []
for year in range(2018, 2023):
    r = load_by_product(
        product_id="DP1.00094.001",
        sites=["HARV"],
        start_date=f"{year}-01",
        end_date=f"{year}-12",
        release="RELEASE-2026",
    )
    tables.append(r.tables["SWS_30_minute"])
swc = pd.concat(tables, ignore_index=True)
```

### Site-chunking

```python
per_site = {}
for site in ["HARV", "BART", "SCBI"]:
    r = load_by_product(
        product_id="DP1.10022.001",
        sites=[site],
        start_date="2018-01",
        end_date="2022-12",
        release="RELEASE-2026",
    )
    per_site[site] = r.tables["bet_fielddata"]
```

## Dask handoff

For sensor-stream products that still exceed memory after chunking, convert to parquet and read lazily with `dask.dataframe` or `pyarrow.dataset`.

## Cache reuse

`NEON_CACHE_DIR` is the canonical on-disk cache. `neonutilities` detects already-downloaded bundles and skips refetching, so a retry after a partial failure is free.

## Never reimplement

If a chunking recipe requires patching `neonutilities` itself, stop and file an issue upstream. Do not fork the stacker into the agent.
