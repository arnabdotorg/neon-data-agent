# Reading a Coverage Report

## What the matrix tells you

- Cells list overlapping months between the requested window and the product's published months.
- Empty cell means that site has no coverage for that product in the requested window. This is a **hard stop** for any analysis that requires data at that site.
- A sparse but nonzero cell means you have data, but possibly not enough for the statistic you want.

## "Enough" is question-dependent

- **Trend detection**: usually at least 5 complete seasonal cycles (years) of overlap.
- **Mean estimation**: at least a few replicates per group; what counts as a replicate depends on the bout/plot structure.
- **Annual model fit**: at least a few full years at each site.
- **AOP cross-year**: AOP is annual at best; "enough" often means at least two flight campaigns.

## When to shrink

If the matrix has some rich rows and some empty rows, prefer shrinking the site list to the rows with coverage rather than widening the time window. Widening the window usually brings in release-boundary problems (mixing RELEASE-2026 with earlier releases).

## When to expand the window

Only expand the window if the scientific question tolerates it and the release is the same throughout. Always record the final window in the `ProvenanceLogger`.

## What to log

- Final site × product × month set used
- Any sites dropped for insufficient coverage, with the minimum-months threshold that was applied
- A provenance note on why the final window was chosen
