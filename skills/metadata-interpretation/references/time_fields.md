# NEON time fields

NEON's time handling is mostly consistent, with a few product-specific exceptions to watch for.

## Common fields

- **`startDateTime` / `endDateTime`** — UTC, ISO 8601. The canonical time range for an instrumental measurement interval.
- **`collectDate`** — local date (no time) of a field collection event (TOS/AOS).
- **`setDate`** / **`endDate`** — for trap-based products, the dates the traps were set and retrieved. The **effective** observation period is `[setDate, endDate]`.
- **`publicationDate`** — when NEON released this record. Never use for analysis.

## Time zone

All `...DateTime` fields are UTC. The agent must not assume local time. When fusing with external daily data (Daymet, station gauges), convert windows to the external source's time zone explicitly.

## Bouts

Bout windows span `setDate` to `endDate`; the `collectDate` in many products is `endDate` by convention. When aggregating lead-up windows (e.g. 30-day precipitation preceding a bout), the window end must be `endDate`, not `setDate`.

## Water years

Some aquatic analyses use the USGS water year (Oct 1 – Sep 30). Always convert and label explicitly — a calendar-year analysis and a water-year analysis can disagree.
