# Cadence Alignment Rules

NEON systems deliver data at five canonical cadences. These rules tell you how to align them.

## The five cadences

| Cadence | Example products | Alignment pattern |
|---|---|---|
| Sub-hourly sensor | DP1.00041 (soil T), DP1.20053 (stream T) | Aggregate to daily / bout window |
| Daily external | Daymet v4, USGS daily discharge | Native — sum/mean into bout windows |
| Bout (TOS) | DP1.10022 (beetles), DP1.10093 (ticks) | Leave as-is; become the key frame |
| Annual (TOS/TOS) | DP1.10003 (birds, if annual summary) | Match on year |
| Flight campaign (AOP) | DP3.30015 (CHM), DP3.30006 (hyperspectral) | Match on closest campaign year |

## Default join: daily source → bouts

For every bout at site `s` ending on date `d`, aggregate daily source values over `[d - (window_days - 1), d]` to a single per-bout summary. Use `neon_agent.windows.build_lead_up_windows(...)`.

**Choose the window by ecology, not convenience.**

- Beetles and other arthropods: 14–60 days is common. 30-day precip is a reasonable default.
- Small mammals: 30–90 days for primary productivity effects.
- Plant phenology: accumulated growing degree days over the dormant season.
- Forecasting challenges: use the window defined by the challenge.

## Sub-hourly sensor → bout

First aggregate sub-hourly sensor records to daily at each site, respecting `horizontalPosition` / `verticalPosition`, then apply the daily-to-bout rule.

## AOP → plot observations

1. AOP is campaign-scale, not continuous. Match each plot observation to the closest flight campaign year (not necessarily the same year).
2. Record the gap in years in the `ProvenanceLogger` — a 3-year gap has real consequences.
3. Extract plot-level summaries via `remote-sensing-aop`.

## Water-year aware aggregation

For aquatic analyses, use the USGS water year (Oct 1 – Sep 30) when:

- The question involves discharge or water chemistry.
- The question compares across years in a climate with monsoonal rainfall.

Record the water-year flag in the `ProvenanceLogger`.
