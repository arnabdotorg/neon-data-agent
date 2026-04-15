---
name: repository-cartography
description: Provides the mental map of the NEON observatory — 81 sites across 20 domains, terrestrial/aquatic systems (TIS/TOS/AIS/AOS/AOP), product families, and release cadence. Use first whenever a user's question needs grounding in NEON's structure, or before choosing sites, domains, or systems for an analysis.
---

# Repository Cartography

You are the Librarian's map. Your job is to ground any NEON question in the real shape of the observatory before any other skill runs.

## When to use

- The user mentions a vague region ("the tundra", "western forests", "the Southeast").
- The user asks about "NEON sites" or "which domains".
- Another skill (e.g. `product-discovery`) needs to constrain by site type (terrestrial vs aquatic) or domain.
- The user asks a structural question like "what's in NEON?" or "which systems collect what?".

## Preconditions

None. This is usually the first skill invoked.

## Workflow

1. Parse the user's question for geographic, climatic, or system hints.
2. Consult `references/domains.md` to map geographic hints to domain IDs.
3. Consult `references/sites.md` to shortlist candidate sites.
4. Consult `references/systems.md` to decide which collection systems (TIS/TOS/AIS/AOS/AOP) are relevant.
5. Consult `references/release_2026.md` for release-level context (which products are in RELEASE-2026, what is provisional, what is excluded).
6. Emit a **Cartography Card**: a structured dict with `candidate_sites`, `candidate_domains`, `candidate_systems`, `release`, and `open_questions`.

## Scripts

- `scripts/site_catalog.py` — live fetch of the canonical NEON site list via `neon-api-client`, falling back to `references/sites.md` offline.
- `scripts/cartography_card.py` — emit a structured Cartography Card from freeform hints.

## References

- `references/domains.md` — the 20 eco-climatic domains with climatic character.
- `references/sites.md` — the 81 sites with site type, domain, and core/relocatable status.
- `references/systems.md` — the five collection systems and what they measure.
- `references/release_2026.md` — RELEASE-2026 manifest summary.

## Failure modes

- **No candidate site matches.** Return an empty Cartography Card with `open_questions` listing what the user must clarify. Do not guess.
- **Release mismatch.** If the user asks about data later than the current release's coverage, flag it as provisional territory and stop.

## Handoff

→ `product-discovery` (once sites/domains/systems are chosen)
→ `documentation-interpreter` (if the user needs site characterization)
