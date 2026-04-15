---
name: qa-qc-guardian
description: Enforces the Strict QA/QC directive. Inspects NEON quality flag columns (finalQF, sciRvwQF, validCalF, product-specific flags), excludes invalid records with a logged reason, and distinguishes "missing because not collected" from "present but failed QA". Use on every stacked product before analysis.
---

# QA/QC Guardian

The Skeptic's first hard gate. Raw NEON data is messy on purpose — sensors fail, calibrations drift, field crews flag suspect records. This skill's job is to make those exclusions explicit and auditable.

## When to use

- Always, immediately after `neon-ingestion-stacker`, before `schema-validation`'s `QAClean` gate.
- Again before any cross-product join, on each product.

## Preconditions

- A stacked DataFrame for a NEON product.
- Ideally the product's variables file (via `metadata-interpretation`) to confirm which flag columns apply.

## Workflow

1. Identify flag columns. The default set is `finalQF`, `sciRvwQF`, `validCalF`. Product-specific overrides live in `references/product_flag_rules.md`.
2. Compute the exclusion mask:
   ```
   excluded = (finalQF != 0)
             | (sciRvwQF != 0 where present)
             | (validCalF == 0 where present)
   ```
3. Split the frame into `clean` and `excluded`.
4. Build an **audit** describing each excluded group by flag value, count, site, and time range.
5. Push one `QCExclusion` record per group into the `ProvenanceLogger`.
6. Return `(clean, audit)`.

## Missing vs failed

- **Missing** — the row does not exist (sensor gap, field crew skipped). These are not "excluded"; they are gaps. Report them via `coverage-planner`.
- **Failed** — the row exists with a non-zero flag. These are excluded here and logged.
- Never conflate the two. The downstream analysis must know whether a zero is "no beetles caught" or "bout was not sampled."

## Scripts

- `scripts/flag_audit.py` — produce the audit dataframe and exclusion mask.
- `scripts/split_clean_vs_flagged.py` — split a stacked dataframe into clean / excluded frames and a per-group audit.

## References

- `references/product_flag_rules.md` — per-product overrides of the default flag handling.
- `references/flag_glossary.md` — what each flag value actually means.

## Failure modes

- **Missing flag column.** If the product has no `finalQF`, consult the variables file. Do **not** default to "all clean."
- **All rows flagged.** Possible real-world outcome. Return the empty clean frame and a detailed audit; let the Ecologist decide whether the analysis can proceed.

## Handoff

→ `schema-validation` with the `QAClean` schema
→ `spatiotemporal-join-planner` (only after the clean frame is validated)
