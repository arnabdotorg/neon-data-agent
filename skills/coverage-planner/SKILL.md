---
name: coverage-planner
description: Pre-flight check of site × time × product overlap before any download. Computes which sites have which products for which months, and returns either an overlap matrix or a CoverageError if the requested combination doesn't exist. Use before every neon-ingestion-stacker call.
---

# Coverage Planner

The cheapest bug in a NEON analysis is the one you catch before downloading a gigabyte. This skill runs the pre-flight.

## When to use

- After `product-discovery` has returned a candidate product set.
- Before `neon-ingestion-stacker` is invoked.
- When the user asks "how much data do we actually have for this?"

## Preconditions

- A list of product IDs.
- A list of site codes.
- A `(start, end)` window.

## Workflow

1. For each `(product, site)` pair, fetch the product's `siteCodes[*].availableMonths` via `neon-api-client`.
2. Intersect the requested window with each pair's available months.
3. Build an overlap matrix: rows = products, columns = sites, cells = list of overlapping months.
4. Compute summary counts: total product-months, minimum months per pair, maximum gap.
5. If any product has zero overlap at any site, return `overlap=0` and raise a `CoverageError` **if** the analysis requires all pairs (caller decides).
6. Emit a **Coverage Report** — structured dict consumed by `spatiotemporal-join-planner`.

## Scripts

- `scripts/overlap_matrix.py` — the overlap computation + CLI.
- `scripts/coverage_report.py` — generate a summary report from the matrix.

## References

- `references/interpretation.md` — how to read the matrix; what counts as "enough overlap."

## Failure modes

- **No overlap at all** — raise `CoverageError` with the empty combination.
- **Partial overlap** — return the matrix, let the Ecologist decide whether to shrink the site set or the time window.

## Handoff

→ `neon-ingestion-stacker` (once coverage is confirmed)
→ `spatiotemporal-join-planner` (once sites and windows are settled)
