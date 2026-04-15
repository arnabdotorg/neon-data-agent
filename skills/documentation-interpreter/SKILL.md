---
name: documentation-interpreter
description: Fetch and summarize NEON documentation — ATBDs, protocols, user guides, spatial data docs, site characterization reports — and extract the assumptions, variables, and caveats the agent must respect before analysis. Use before analyzing any product the agent has not already read the docs for.
---

# Documentation Interpreter

The Metadata First directive requires the agent to read the doc before touching the data. This skill makes that cheap.

## When to use

- `product-discovery` has returned candidate products; read their protocols.
- A user asks "how was this measured?" or "what are the assumptions?"
- Before writing a pandera schema for a new product — confirm column semantics.
- When `qa-qc-guardian` reports an unfamiliar flag column.

## Preconditions

- A document ID from the NEON document library, or a product ID whose primary docs can be looked up.

## Workflow

1. Resolve the document ID. If the caller passed a product ID, use `scripts/fetch_doc.py --for-product DP1.XXXX.XXX` to list the associated documents.
2. Fetch the PDF or markdown body via `neon-api-client` (`/documents/{id}` endpoint).
3. Run `scripts/extract_assumptions.py` to pull out:
   - Core measurement semantics (what is actually measured; what a "plot" or "bout" means here)
   - Known assumptions (e.g. sensor calibration interval)
   - Known caveats (e.g. "do not interpret bout zero-counts as true absence without…")
   - Variable definitions for columns the agent will touch
4. Emit a **Documentation Digest** (structured dict) and attach it to the `ProvenanceLogger` notes.
5. Cache the digest under `NEON_CACHE_DIR/doc_digests/` keyed by document ID.

## Scripts

- `scripts/fetch_doc.py` — fetch a document or list documents for a product.
- `scripts/extract_assumptions.py` — heuristic extraction of variable definitions and caveats from a doc body.

## References

- `references/doc_library_map.md` — map from document category → typical ID patterns.
- `references/must_read_per_product.md` — curated list of primary docs for the most-used products.

## Failure modes

- **Document not found.** Return the failure structured; do not hallucinate content from the product name.
- **PDF unreadable.** Fall back to any available HTML or cached digest.

## Handoff

→ `metadata-interpretation` (compare doc statements to the variables file)
→ `qa-qc-guardian` (register product-specific flag rules)
→ `schema-validation` (write/adjust the pandera contract)
