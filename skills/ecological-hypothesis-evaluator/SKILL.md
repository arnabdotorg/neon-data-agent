---
name: ecological-hypothesis-evaluator
description: The agent's reflection loop. Triggers when a skill raises ValidationError, QCError, CoverageError, or a statistical-workflows model reports poor fit. Reads the structured error, re-evaluates the hypothesis ecologically, and emits a minimal recovery plan that routes the agent back to the specific upstream skill that must change. Also enforces a 3-attempt loop budget so the agent cannot ping-pong indefinitely.
---

# Ecological Hypothesis Evaluator

This is the only skill that **reads errors as first-class inputs**. Every other skill in the repository is a forward stage: it produces data, schemas, joins, or reports. When something fails, the Skeptic persona raises a typed exception — but without this skill, the agent has to improvise its next move. This skill is the controller that turns "failure" into "the minimal correction."

## Where this lives in the stack

Together with `provenance-reporter`, this skill forms the **Reasoning layer**:

- `provenance-reporter` — terminal. Closes the loop on a successful run.
- `ecological-hypothesis-evaluator` — recovery. Closes the loop on a failed run, either by dispatching a fix or by cleanly terminating the attempt.

It sits above all of the other 15 skills. It never fetches data or computes anything scientific itself; it only reads diagnostics and routes.

## When to use

- **Hard failures (typed exceptions from `neon_agent.errors`):**
  - `ValidationError` — a `pandera` gate failed in `schema-validation`.
  - `QCError` — `qa-qc-guardian` excluded so much data that the analysis cannot proceed.
  - `CoverageError` — `coverage-planner` found no site × time × product overlap.
  - `ProvenanceError` — a required provenance field is missing (upstream bug, but recoverable by retrying the stage).
- **Soft failures (statistical diagnostics):**
  - `statistical-workflows` reports severe overdispersion, heteroscedasticity, spatial autocorrelation, or non-normal residuals.
  - The fused dataset yields biologically nonsensical point estimates (e.g. a negative precipitation effect with an implausible magnitude).

## Preconditions

- The structured exception object (typed dataclass from `neon_agent.errors`) **or** a model diagnostic report.
- The original user question.
- The current loop count from `LoopBudget` (see `scripts/loop_budget.py`).
- The `ProvenanceLogger` so far — the evaluator appends a note recording what was reconsidered.

## Workflow

1. **Error diagnosis (Skeptic voice).** Parse the structured error with `scripts/diagnostic_parser.py`. Classify it:
   - *Mathematical* — a type/shape/CRS/window mismatch.
   - *Ecological* — a missing covariate, wrong nesting level, wrong model family.
   - *Coverage* — the site × time × product intersection is insufficient.
   - *Reproducibility* — a provenance field was never populated upstream.
2. **Ecological re-framing (Ecologist voice).** Consult `references/statistical_troubleshooting.md` and `scripts/covariate_suggester.py`. Ask:
   - Is the current nesting (plot/site/domain) appropriate?
   - Is the cadence/window defensible for this organism or process?
   - Is there a canonical covariate that is missing (canopy height, elevation, disturbance history, soil moisture)?
   - Does the model family match the data shape (count → negative binomial; proportion → logistic; trend → Mann-Kendall)?
3. **Minimal recovery plan.** Emit a plan with at most **three steps**, each naming a single skill to re-invoke with specific changed parameters. No plan is allowed to change more than one upstream axis at a time — otherwise the Skeptic cannot attribute the next outcome.
4. **Handoff.** Return the plan as a `RecoveryPlan` object and route control back to the named skill. Record the attempt in the `LoopBudget` and in the `ProvenanceLogger` notes.
5. **Clean termination.** If `LoopBudget.attempts >= 3` without success, this skill **stops the run**, invokes `provenance-reporter` on the failed state, and returns a structured "cannot test this hypothesis with current NEON data" answer that cites the three attempts and why each failed.

## Scripts

- `scripts/diagnostic_parser.py` — turns a structured `NeonAgentError` (or a statsmodels / pandera report) into a normalized `Diagnosis` dict. Never scrapes tracebacks — operates on the typed exception dataclasses.
- `scripts/covariate_suggester.py` — maps a target variable phrase to the NEON + external covariates most commonly needed to make its model defensible.
- `scripts/loop_budget.py` — tiny in-process counter with a hard cap of 3. Other skills can consult it to decide whether to keep retrying.

## References

- `references/statistical_troubleshooting.md` — residual-shape → distribution mapping, with ecological commentary (overdispersion, zero inflation, autocorrelation, heteroscedasticity).
- `references/failure_taxonomy.md` — canonical error classifications and the skill each class routes to.

## Failure modes

- **Unknown error type.** If the diagnostic parser cannot classify the failure, the skill logs it, **does not guess**, and terminates the loop early with a provenance note. Guessing is how bad conclusions get shipped.
- **More than 3 attempts.** Terminate, emit provenance, explain what was tried. This is non-negotiable.
- **Plan changes more than one axis.** Invalid plan — the skill rewrites it to a single-axis change or terminates.

## Handoff

- → `product-discovery` (when the failure requires a new covariate or product)
- → `coverage-planner` (when the site/time intersection must shrink or shift)
- → `spatiotemporal-join-planner` (when the window or CRS was ecologically flawed)
- → `qa-qc-guardian` (when the QA rule was too strict or too loose for the product)
- → `schema-validation` (when a schema was mis-specified upstream)
- → `statistical-workflows` (when only the model family needs to change)
- → `provenance-reporter` (at termination, success or failure)
