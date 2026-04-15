---
name: forecasting-efi
description: Scaffold and score EFI-NEON Forecasting Challenge submissions — aquatic DO and water temperature, terrestrial carbon/water, phenology greenness, beetles, ticks. Uses the challenge's official target files and scoring tooling; never reimplements the scorer. Use when the user wants to build, test, or submit a forecast.
---

# Forecasting (EFI-NEON Challenge)

The Ecological Forecasting Initiative runs the EFI-NEON Forecasting Challenge, a recurring benchmark built on NEON products. It is the natural forecasting sandbox for the agent.

## When to use

- The user wants to build a forecast for one of the challenge themes.
- The user wants to backtest against historical targets.
- The user wants to score a forecast with the official tooling.

## Preconditions

- A theme selection from `references/efi_themes.md`.
- NEON target data pulled via `neon-ingestion-stacker` OR the challenge's prepared target file.

## Workflow

1. Pick the theme. The skill knows the target variable, cadence, horizon, and scoring rule for each theme.
2. Fetch the target data for the training window via `scripts/fetch_targets.py`.
3. Fit a baseline with `scripts/baseline_models.py`:
   - Persistence baseline (yesterday's value)
   - Climatology baseline (day-of-year mean)
   - A user-specified model via a Python entry point
4. Generate forecast samples (ensemble forecasts are required by the challenge).
5. Score against holdout targets with the challenge's official scoring package when available, or a CRPS fallback.
6. Log everything through `provenance-reporter` — theme, horizon, training/test split, baseline scores, and user model scores.

## Scripts

- `scripts/fetch_targets.py` — wraps the challenge target file locations.
- `scripts/baseline_models.py` — persistence + climatology baselines with CRPS.
- `scripts/score_forecast.py` — score a user forecast against held-out targets.

## References

- `references/efi_themes.md` — the challenge themes, targets, horizons, and scoring rules.
- `references/submission_conventions.md` — file name conventions and the forecast schema.

## Failure modes

- **Theme is inactive** (a challenge theme has ended). Return the last-active target window and note the inactivity.
- **Target data gap.** Treat gaps as gaps, not zeros; CRPS scoring ignores them naturally.
- **Custom model fails to fit.** Return the baseline scores and the error; the user decides whether to iterate.

## Handoff

→ `statistical-workflows` (for uncertainty visualization)
→ `provenance-reporter`
