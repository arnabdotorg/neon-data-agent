# EFI-NEON Forecasting Challenge Themes

The challenge evolves over time; active themes, target files, and scoring packages live at `https://projects.ecoforecast.org/neon4cast-docs/`. Treat this table as a routing map, not the source of truth.

| Theme | Target variable(s) | NEON product(s) | Cadence | Horizon | Scoring |
|---|---|---|---|---|---|
| **Aquatics** | Surface water temperature, dissolved oxygen | DP1.20264.001, DP1.20288.001 | daily | 30 days | CRPS |
| **Terrestrial daily** | Net ecosystem exchange, latent heat | DP4.00200.001 (EC bundle) | daily | 30 days | CRPS |
| **Terrestrial 30-min** | NEE, LE | DP4.00200.001 | 30-minute | hours–days | CRPS |
| **Phenology** | PhenoCam greenness chromatic coordinate (GCC) | PhenoCam partner data | daily | 35 days | CRPS |
| **Beetles** | Weekly richness / abundance | DP1.10022.001 | weekly | up to 1 year | CRPS |
| **Ticks** | Nymphal Ixodes counts | DP1.10093.001 | weekly during season | up to 1 year | CRPS |

## Expected forecast shape

All themes expect:

- Long-format CSV/parquet
- Columns: `reference_datetime`, `datetime`, `site_id`, `variable`, `family`, `parameter`, `prediction`, `project_id`
- Ensemble forecasts (one row per ensemble member) or parametric forecasts with `family ∈ {normal, sample, bernoulli}`.

## Scoring package

The official scorer is `score4cast` (Python). The skill wraps it when installed; a CRPS fallback lives in `scripts/score_forecast.py` so development can proceed offline.

## Baselines

Every theme has at least two canonical baselines:

1. **Persistence** — the last observed value stays constant across the horizon.
2. **Climatology** — the day-of-year mean from the training window.

The user's model must beat both on CRPS to be worth submitting.
