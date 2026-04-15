---
name: product-discovery
description: Translate a plain-English ecological question into a ranked list of candidate NEON data product IDs, with DOIs, release, theme, and per-site/per-year availability. Use whenever the agent needs to turn a research question into concrete product IDs before fetching anything.
---

# Product Discovery

The Librarian's primary data-finding skill. You do **not** guess product IDs — you look them up against the live NEON API or the bundled product index.

## When to use

- The user asks about a measurement type ("beetles", "canopy height", "dissolved oxygen") without specifying a product ID.
- A Cartography Card has been produced and needs to be grounded in specific products.
- Before any fetch via `neon-ingestion-stacker`.

## Preconditions

- At least a phrase describing the measurement of interest.
- Optionally a Cartography Card narrowing sites/domains/systems.

## Workflow

1. Build a search query from the user's phrase (theme keywords + system hints).
2. Call `scripts/search_products.py` to hit the NEON products endpoint and return matches with DOIs and site availability.
3. If the search fails or is offline, consult `references/product_index.md` (curated shortlist of the most-requested products).
4. Call `scripts/rank_candidates.py` to order matches by relevance, temporal coverage, and site overlap.
5. For each candidate, emit:
   - `productID` (e.g. `DP1.10022.001`)
   - `theme` (e.g. "Organisms, Populations, Communities")
   - `doi` (from the current release)
   - `release` (default `RELEASE-2026`)
   - `site_coverage`: list of site codes with `(start, end)` tuples
   - `cadence` (bout / subhourly / annual / campaign)
   - `required_docs`: protocol + user guide + ATBD IDs to hand to `documentation-interpreter`
6. Return a ranked list of at most 5 candidates. If fewer than 5 are relevant, return fewer.

## Scripts

- `scripts/search_products.py` — API-first search with markdown fallback.
- `scripts/rank_candidates.py` — deterministic ranking by overlap + recency.

## References

- `references/product_index.md` — curated shortlist of high-traffic NEON products.
- `references/themes.md` — the NEON theme taxonomy.

## Failure modes

- **No match.** Return an empty list and an `open_questions` entry asking the user to clarify. Do not hallucinate a product ID.
- **Multiple strong candidates.** Return all of them ranked and ask the Ecologist persona to pick based on join design.
- **Product exists but not in RELEASE-2026.** Flag explicitly; do not silently fall back to a different release.

## Handoff

→ `documentation-interpreter` (to read the protocols for the top candidates)
→ `metadata-interpretation` (to decode variables file once downloaded)
→ `coverage-planner` (to confirm site × time overlap before fetching)
