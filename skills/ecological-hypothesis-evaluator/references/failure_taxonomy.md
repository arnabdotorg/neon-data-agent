# Failure Taxonomy

Every error the agent can see, classified and routed.

## Typed errors (from `neon_agent.errors`)

| Error class | Source skill | Classification | Default route |
|---|---|---|---|
| `ValidationError` | `schema-validation` | Mathematical (shape/type/range) | If about a QA column → `qa-qc-guardian`; otherwise → `metadata-interpretation` |
| `QCError` | `qa-qc-guardian` | Ecological (wrong flag rule) OR Coverage (all rows bad) | `metadata-interpretation` then `qa-qc-guardian` |
| `CoverageError` | `coverage-planner` | Coverage | `coverage-planner` with a narrower site set or shifted window |
| `ProvenanceError` | `provenance-reporter` | Reproducibility (upstream bug) | Re-invoke the upstream skill that should have recorded the missing field |

## Soft failures (model diagnostics)

| Signal | Classification | Default route |
|---|---|---|
| Overdispersion | Ecological | `statistical-workflows` (NB or ZINB) |
| Heteroscedastic residuals | Mathematical | `statistical-workflows` (GLM with log link) |
| Spatial autocorrelation | Ecological | `statistical-workflows` (add random effect) |
| Temporal autocorrelation | Ecological | `statistical-workflows` (AR(1) or Mann-Kendall) |
| Implausible magnitude | Mathematical (units/CRS) | `spatiotemporal-join-planner` |
| Implausible sign | Ecological (missing covariate) | `product-discovery` for the missing covariate |

## The one-axis rule

A recovery plan may only change **one** upstream axis per attempt. Changing two axes simultaneously makes the next failure impossible to attribute. If the evaluator wants to change more than one axis, it must queue the second change for a subsequent iteration — subject to the 3-attempt loop budget.
