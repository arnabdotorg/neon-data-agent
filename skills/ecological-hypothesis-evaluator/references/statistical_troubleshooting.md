# Statistical Troubleshooting Cheat Sheet

A residual-shape → distribution/model mapping. Each row tells the evaluator what the upstream skill should change.

| Diagnostic | Likely cause | Minimal fix | Skill to route to |
|---|---|---|---|
| Overdispersion in count model (variance ≫ mean) | Poisson is wrong; counts are patchy | Switch to Negative Binomial GLM | `statistical-workflows` |
| Excess zeros in count model | Structural zeros (bout ran, no target observed) | Zero-inflated NB, or split "present but zero" from "not sampled" | `statistical-workflows` + `qa-qc-guardian` |
| Heteroscedastic residuals, right-skewed | Wrong scale | Log-transform OR switch to GLM with a log link | `statistical-workflows` |
| Strong residual spatial autocorrelation | Nesting ignored | Add site (and/or plot) as a random effect | `statistical-workflows` |
| Strong residual temporal autocorrelation | Serial dependence not modeled | AR(1) error structure or Mann-Kendall instead of OLS | `statistical-workflows` |
| Near-zero effect with wide CI | Window length is wrong OR covariate is missing | Change the window OR fetch an additional covariate | `spatiotemporal-join-planner` OR `product-discovery` |
| Implausibly large effect | Units or CRS mismatch upstream | Re-run CRS align or unit check | `spatiotemporal-join-planner` |
| `ValidationError` on `finalQF` | QA rule wrong for this product | Consult `qa-qc-guardian/references/product_flag_rules.md` | `qa-qc-guardian` |
| `CoverageError` at multiple sites | Time window too tight or sites too demanding | Shrink site set OR shift window | `coverage-planner` |
| `QCError`: all rows failed | QA rule likely mis-specified, not the data | Re-check flag columns against the variables file | `metadata-interpretation` → `qa-qc-guardian` |

## Ecological commentary

- **Overdispersion in organismal data is the default, not the exception.** If a count model does not look overdispersed, double-check it — you may be averaging.
- **Zero inflation from bouts.** A bout run with zero target taxa is a *real* zero, not a missing. The guardian should mark them as such before any count model runs.
- **Window length is the single biggest lever.** Doubling a lead-up window often flips a correlation. Always sensitivity-test it.
- **Nesting dominates degrees of freedom.** A flat OLS with 3000 bout rows really has ~10 site-level degrees of freedom.
