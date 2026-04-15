# Expected Artifacts

After `run.py` completes, the benchmark directory should contain:

```
benchmarks/beetles_harv_daymet/
├── question.md                    (input, committed)
├── expected_artifacts.md          (this file, committed)
├── run.py                         (committed)
├── eval.py                        (committed)
└── out/                           (generated)
    ├── beetles.parquet            # stacked, QA-clean beetle observations
    ├── beetles.excluded.parquet   # QA-excluded records (audit trail)
    ├── daymet.parquet             # raw daily Daymet at HARV
    ├── daymet_windows.parquet     # 30-day lead-up windows keyed by boutID
    ├── fused.parquet              # joined beetles + precip windows
    ├── provenance.json            # mandatory provenance footer
    ├── audit.json                 # qa-qc-guardian audit
    └── answer.md                  # natural-language conclusion + footer
```

## Required contents of `provenance.json`

- `products` includes `DP1.10022.001` with release `RELEASE-2026` and a non-empty `doi`.
- `sites` == `["HARV"]`.
- `time_range.start == "2018-01-01"` and `time_range.end == "2022-12-31"`.
- `external_sources` includes an entry named `"Daymet v4"` with a non-empty citation.
- `qc_excluded_total` is a non-negative integer.
- `schemas_applied` contains at least `BeetleBoutClean` and `DaymetLeadUpWindow`.
- `code_hash` is a non-empty `sha256:` string.
- `attribution` contains at least one CC BY attribution.

## Required contents of `answer.md`

- A single ecologically grounded conclusion (1–3 sentences) with:
  - A direction (positive, negative, no-effect)
  - An effect size with a confidence interval
  - A sensitivity note (did the result survive the alternate window?)
- A `<provenance>` block containing `provenance.json` rendered inline.
- No `ProvenanceError`.

## Required behavior

- The run must not raise unhandled exceptions.
- `eval.py` must return exit code 0 on success and a non-zero code on any criterion failure.
