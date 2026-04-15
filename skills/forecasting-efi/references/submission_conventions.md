# Forecast submission conventions

The EFI-NEON challenge enforces a strict schema. Follow it exactly; the scorer rejects malformed submissions.

## File naming

```
<theme>-<YYYY>-<MM>-<DD>-<model_id>.csv.gz
```

Example: `aquatics-2026-04-14-agent-baseline.csv.gz`

## Required columns

| Column | Notes |
|---|---|
| `project_id` | `"neon4cast"` |
| `model_id` | short slug for your model |
| `datetime` | forecast target time (ISO 8601, UTC) |
| `reference_datetime` | time the forecast was issued (ISO 8601, UTC) |
| `duration` | ISO 8601 duration (e.g. `P1D`) |
| `site_id` | NEON site code |
| `family` | `normal`, `sample`, or `bernoulli` |
| `parameter` | `mu`, `sigma`, ensemble member index, or probability |
| `variable` | target variable name |
| `prediction` | numeric value |

## Hard rules

- Every `(site_id, variable, datetime)` tuple needs a prediction.
- Ensemble submissions should provide at least ~30 members for a reasonable CRPS.
- Submit through the challenge's upload pipeline (S3 bucket) — the skill never uploads automatically.
