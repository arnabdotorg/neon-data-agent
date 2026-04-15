---
name: provenance-reporter
description: Emits the mandatory provenance footer for every agent output — NEON product DOIs, release version, site set, time range, QA exclusions, schemas applied, external sources, CC BY attribution, and code hash. The agent cannot return a final answer without calling this. Use as the very last step.
---

# Provenance Reporter

The Reproducibility directive ends here. This skill wraps `src/neon_agent/provenance.ProvenanceLogger` and produces the structured footer that every answer must carry.

## When to use

- **Always**, as the last step before returning a final answer.
- Never skip. If the logger is under-populated, `ProvenanceError` is raised and the agent must go back and fill in the gaps.

## Preconditions

- A `ProvenanceLogger` that has accumulated records throughout the run:
  - At least one `ProductRef`
  - At least one site
  - A `time_range`
  - At least one schema applied
  - Zero or more external sources, QC exclusions, and notes

## Workflow

1. Call `logger.emit(code_hash=...)`. This validates the required fields and returns a dict.
2. Compute a code hash over the scripts used via `logger.hash_code([...])`. Include every script that touched the data.
3. Write the dict to `provenance.json` in the output directory.
4. Also embed the dict into the text answer as a `<provenance>...</provenance>` block.
5. If any field is missing, `ProvenanceError` is raised — catch it at the agent's top-level loop and report the missing fields to the user.

## Scripts

- `scripts/emit_footer.py` — CLI helper that builds a footer from a JSON config and writes it out.

## References

- `references/footer_contract.md` — the exact shape of the footer and what every field means.
- `references/citation_strings.md` — canonical citation strings per source.

## Failure modes

- **`ProvenanceError`** — the logger is under-populated. Common missing fields:
  - `products` (the analysis used a product but forgot to call `record_product`)
  - `sites` (never populated)
  - `time_range` (forgot to call `record_time_range`)
  - `schemas_applied` (the Skeptic gates were bypassed)
- Each missing field is a bug in an upstream skill, not in this one.

## Handoff

→ (none — this is the final skill)
