# Product-specific flag rules

Most NEON tabular products use `finalQF` as the single bottom-line flag. These are the exceptions and extras the agent must know about.

## TIS sensor products (air temperature, soil, precipitation, radiation)

- **Primary flag**: `finalQF`
- **Also inspect**: `sciRvwQF`, `validCalF`
- **Rule**: exclude if any of the three signals a problem.
- **Gap policy**: missing timestamps are gaps, not exclusions.

## Eddy covariance bundle (`DP4.00200.001`)

- **Primary flag**: `qfqm` flags attached to every flux component.
- **Also inspect**: `qfFinl` at the 30-min record level, footprint-related diagnostics.
- **Rule**: per-variable. A bad NEE flag does not invalidate the latent heat record.
- **Consult**: the EC user guide and ATBD before any analysis; this product is unusual.

## TOS beetle product (`DP1.10022.001`)

- **Primary flag**: no single column. Use:
  - `identificationQualifier` — anything non-empty means the ID is tentative.
  - `sampleCondition` — non-"OK" means the physical sample was compromised.
  - `remarks` — free text; surface to the user when non-empty.
- **Rule**: exclude records whose `sampleCondition` is not "OK". Flag (but do not exclude) records with a non-empty `identificationQualifier` — the Ecologist decides whether tentative IDs are acceptable for the question.

## TOS tick product (`DP1.10093.001`)

- **Primary flag**: `sampleCondition`, `targetTaxaPresent`
- **Rule**: a "N" in `targetTaxaPresent` means the bout was run but no ticks were caught — this is a **real zero**, not an exclusion.

## AIS water quality (`DP1.20288.001`)

- **Primary flag**: `finalQF` per parameter (DO, pH, conductance, turbidity, chlorophyll).
- **Rule**: per-parameter. Do not exclude a DO record because the chlorophyll sensor failed.

## AOP rasters

- **Primary flag**: nodata values (`-9999` or similar) in the raster itself.
- **Rule**: mask nodata before any statistics; never average across a no-data mask.
