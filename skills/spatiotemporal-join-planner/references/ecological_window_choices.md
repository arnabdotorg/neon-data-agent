# Ecological Window Choices

This is not a recipe book. It is a list of defensible defaults for common NEON + external fusions. Always prefer a number that the user or the referenced literature can justify.

| Question | Source | Window | Rationale |
|---|---|---|---|
| Ground beetle abundance vs precipitation | Daymet precip | 30-day cumulative lead-up | Captures soil moisture and prey availability at adult activity scale |
| Tick counts vs temperature | Daymet tmin/tmax | 14-day mean lead-up | Ticks respond quickly to warm spells |
| Plant phenology onset vs GDD | Daymet tmax | Accumulated GDD from Jan 1 (base 10°C) | Canonical phenology model |
| Small mammal abundance vs NDVI | MODIS NDVI | 90-day mean lead-up | Primary productivity drives food supply with lag |
| Stream DO vs air temperature | Daymet tmax / tmin | 7-day mean lead-up | DO tracks recent temperature swings |
| Forest NEE anomaly vs canopy structure | AOP CHM | Same-year campaign | Within-year canopy context |
| Bird diversity vs fire disturbance | MTBS burn perimeters | 3-year window | Post-fire succession |

## Sensitivity expectation

For any window choice the Skeptic should re-run the analysis with at least one alternate window length (e.g. 30 and 60 days) and report whether the conclusion survives.

## Logging

Every join must record:

- Chosen window length (in whatever unit)
- Aggregation rule (sum, mean, GDD)
- The `ProvenanceLogger` note explaining the choice
