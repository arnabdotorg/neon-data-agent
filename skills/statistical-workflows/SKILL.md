---
name: statistical-workflows
description: Exploratory data analysis, uncertainty propagation, trend detection, and hierarchical/panel models that respect NEON's nested design. Use after the data is stacked, QA-filtered, schema-validated, and joined — this is where the Ecologist's job turns into a defensible model.
---

# Statistical Workflows

The Ecologist's analytical toolbox. This skill is intentionally opinionated: a handful of vetted workflows that respect NEON's nested structure (bout × plot × site × domain), rather than a kitchen sink of every stats library.

## When to use

- The data has passed every preceding gate and is ready for modeling.
- The user asks for a descriptive summary, a trend estimate, an effect size, or a hierarchical model.

## Preconditions

- A fused, schema-validated DataFrame from `spatiotemporal-join-planner`.
- A `ProvenanceLogger` populated with every upstream decision.

## Workflow

1. Identify the nesting structure: what is the observation, replicate, cluster, and population? (`references/nesting_rules.md`)
2. Run EDA (`scripts/eda_report.py`): per-site summaries, missingness, coverage across the nesting structure.
3. Pick a model family (`references/model_catalog.md`):
   - OLS for site-level aggregates
   - Generalized linear model for counts or proportions
   - Hierarchical / mixed-effects for cross-site inference
   - Time-series for trend detection (Mann-Kendall, segmented regression)
4. Report effect sizes with uncertainty — never a point estimate alone.
5. Log the model specification, formula, and coefficient table in the `ProvenanceLogger`.

## Scripts

- `scripts/eda_report.py` — quick descriptive summary + missingness audit.
- `scripts/trend_detect.py` — Mann-Kendall + simple linear trend with confidence intervals.

## References

- `references/nesting_rules.md` — how to think about NEON's observation hierarchy.
- `references/model_catalog.md` — vetted models and when to use them.
- `references/uncertainty_propagation.md` — how to carry uncertainty through a pipeline.

## Failure modes

- **Too few replicates.** Refuse to fit a hierarchical model with <3 clusters; fall back to pooled OLS with a warning.
- **Ignored nesting.** A flat OLS across sites that differ in fundamental climate is almost always wrong. Warn.

## Handoff

→ `provenance-reporter` (final step before the output)
