# Model Catalog

A vetted shortlist. Pick the simplest model that matches the data; escalate when the simple model breaks.

## Descriptive

- Per-group summaries (mean, median, quantiles) via `pandas.groupby`.
- Missingness audit by group (rows with NaN, rows excluded by QA).

## Trend

- **Mann-Kendall** (monotonic trend, nonparametric) — best default for NEON time series with gaps.
- **OLS linear trend** with HAC-robust standard errors when residuals are serially correlated.
- **Segmented regression** when the user hypothesizes a change point.

## Count / proportion

- Poisson GLM for unbounded counts with low overdispersion.
- Negative binomial GLM for overdispersed counts (typical for beetles, mammals).
- Logistic GLM for presence/absence or proportions.

## Hierarchical

- Random-intercept mixed model with plot or site as the grouping variable (`statsmodels.mixedlm` or `pymer4`).
- Full Bayesian (`pymc` or `numpyro`) when priors and uncertainty propagation matter and the runtime budget allows.

## Multivariate

- PCA / ordination for biodiversity questions.
- Redundancy analysis (RDA) when you want to constrain on environmental covariates.

## Selection rule

1. Start with descriptive summaries.
2. If the question needs an effect size, pick the narrowest model from the list above that matches the data.
3. If the narrowest model fails assumptions, escalate one rung.
4. If the model still fails, return a structured "cannot model defensibly" note rather than a weak result.
