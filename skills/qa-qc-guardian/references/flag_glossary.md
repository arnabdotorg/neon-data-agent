# Flag Glossary

## Canonical integer flags

| Value | Meaning |
|---|---|
| `0` | Valid — the record passed QA |
| `1` | Failed — excluded by the QA rule |
| `-1` | Not evaluated — QA logic did not run (treat as failed unless the variables file says otherwise) |

## Named science-review flags (partial)

| Column | Non-zero meaning |
|---|---|
| `sciRvwQF` | A human scientist reviewed the record and marked it problematic |
| `validCalF` | Sensor calibration was *not* valid at the time of measurement |
| `sampleCondition != "OK"` | Physical sample compromised (broken, frozen, missing) |
| `identificationQualifier != ""` | Taxonomic identification is tentative |
| `targetTaxaPresent == "N"` | Bout ran, target taxa truly absent (real zero) |

## Value sentinels

Some products use numeric sentinels like `-9999` inside value columns. These are **not** flags — they are missing values that bypassed the flag system. Always coerce to NaN before analysis and record the replacement in the audit.

## Interpretation rule of thumb

If the variables file and the doc disagree, trust the variables file at the ingest stage and surface the discrepancy to the user. Do not guess.
