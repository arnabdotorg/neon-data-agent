# QA Flag Relationships

NEON records carry multiple quality flags and the relationships between them matter.

## Core flag columns

- **`finalQF`** — the single bottom-line flag the agent should act on. `0` = valid; `1` = fail. This is what `qa-qc-guardian` enforces by default.
- **`algQF`** — the automated QA/QC result from the processing pipeline.
- **`sciRvwQF`** — the science-review flag. Non-zero values reflect human-reviewed exclusions and usually override `algQF`.
- **`validCalF`** — indicates whether a sensor calibration was valid for the interval.
- **`*ExpUncertF`**, **`*StdErrF`** — uncertainty-related flags, relevant for Level 2+ products.

## Precedence rule

When multiple flags exist, the effective rule is:

```
bad = (finalQF != 0) OR (sciRvwQF != 0 where present) OR (validCalF == 0 where present)
```

`qa-qc-guardian` applies this rule unless a product's variables file specifies otherwise.

## Missing vs failed

- A missing row in a TIS sensor stream usually means the sensor was offline and should be treated as a **gap**, not a zero.
- A row present with `finalQF == 1` means the reading was taken and rejected by QA. Log the exclusion with the flag value.
- A row present with `finalQF == 0` but a value sentinel (e.g. `-9999`) is a product-specific artifact; always consult the variables file before coercing.

## Product-specific overrides

Some products (organismal TOS data, AOS collections) use different flag field names — `boutQF`, `sampleCondition`, `identificationQualifier`. Always read the variables file before writing a pandera schema.
