# Nesting Rules

NEON observations are deeply nested. Ignoring that nesting produces confident wrong answers.

## The canonical hierarchy

```
observation  ← the unit you model
  └─ trap / sample     (within a bout)
      └─ plot          (e.g. HARV_013)
          └─ site      (HARV)
              └─ domain (D01)
                  └─ network (NEON)
```

## Rule of thumb

- **Per-site analyses**: flat models are fine at the site level.
- **Cross-site analyses**: use random intercepts on site (and usually plot nested within site).
- **Cross-domain analyses**: random intercepts on site; consider domain-level fixed effects for climate differences.
- **Longitudinal within site**: random intercepts on plot, autoregressive error structure if cadence is high.

## Replicate count gotchas

- Beetle bouts at a single site over 5 years often give ~30 observations per plot. Do not treat them as independent — cluster on plot.
- TIS sensor streams at 30-min cadence produce huge N. Real degrees of freedom are orders of magnitude lower. Aggregate to daily or bout before claiming significance.
- AOP campaigns are annual. Cross-year comparisons at a single site have very few replicates.

## Minimum numbers

- **Hierarchical models**: refuse to fit with <5 clusters at the grouping level; fall back to pooled OLS with a warning.
- **Trends**: refuse Mann-Kendall on <10 observations.
- **Correlations**: refuse to report a Pearson r on <15 pairs.
