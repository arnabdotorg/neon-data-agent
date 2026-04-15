# Uncertainty Propagation

Never report a point estimate alone. The goal is a number **with** a defensible interval.

## Sources of uncertainty in a typical analysis

1. **Measurement uncertainty** — sensor precision, taxonomic ID confidence.
2. **QA exclusion uncertainty** — what the conclusion looks like under an alternate exclusion rule.
3. **Window choice uncertainty** — what the conclusion looks like at a different window length.
4. **Sampling uncertainty** — standard errors from the model.
5. **Model-class uncertainty** — OLS vs mixed vs Bayesian; does the answer change?

## The propagation ladder

1. **Always**: report the primary estimate with a standard error or confidence interval.
2. **Usually**: report a sensitivity analysis on at least one upstream choice (exclusion, window, site set).
3. **When it matters**: propagate measurement uncertainty via Monte Carlo or a Bayesian model.
4. **When peer-review expects it**: report model-class uncertainty by running at least two models.

## Skeptic handshake

Every primary result must be paired with the one alternate cut most likely to flip the conclusion. If the conclusion survives, report both. If it does not, return the failure — the analysis is not ready.
