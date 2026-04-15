---
name: neon-ingestion-stacker
description: Download and stitch NEON's zipped site-by-month bundles into analysis-ready pandas tables via the authoritative neonutilities library. Use whenever the agent needs the actual tabular contents of a NEON product after the Librarian has chosen it.
---

# NEON Ingestion Stacker

Wraps `neonutilities.load_by_product` (v1.2.1+), the canonical stacker for NEON tabular products. We do not reimplement stacking — we orchestrate around it, adding provenance hooks, release pinning, and a streaming fallback for very large pulls.

## When to use

- `product-discovery` + `coverage-planner` have confirmed a product and coverage; now fetch it.
- The user explicitly asks for raw product data.

## Preconditions

- `NEON_TOKEN` is set (or anonymous download is still allowed).
- A confirmed product ID, site list, and `(start_date, end_date)`.
- A release tag (default `RELEASE-2026`).

## Workflow

1. Call `scripts/stack_product.py` with the product ID, sites, dates, and release.
2. Under the hood this calls `neon_agent.stacking.load_by_product`, which wraps `neonutilities.load_by_product`, applies release pinning, and excludes provisional data by default.
3. The returned `StackResult` carries: `tables` (dict of dataframes), `variables` (the variables table), `citation` (NEON's recommended string), and the cache `download_path`.
4. Immediately pass each table through `schema-validation` so the Skeptic never sees raw unvalidated data.
5. Record products, release, sites, time range, and citation in the `ProvenanceLogger`.

## Scripts

- `scripts/stack_product.py` — thin CLI around the stacking wrapper.

## References

- `references/stacking_patterns.md` — canonical stacking recipes copied from NEON tutorials (so the agent can reuse known-good patterns).
- `references/large_pull_strategy.md` — what to do when a product is too large for one pull (year-chunking, site-chunking, neon-cache reuse).

## Failure modes

- **`neonutilities` is not installed.** Raise with a clear install instruction.
- **Zero matching files.** The stacker returns empty tables. Hand back to `coverage-planner` to diagnose.
- **Network/permission failure.** Retry via the client's backoff, then raise.

## Handoff

→ `schema-validation` (always next)
→ `qa-qc-guardian`
→ `spatiotemporal-join-planner`
