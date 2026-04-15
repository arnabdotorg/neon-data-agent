# Footer Contract

Every final answer must include this block. It is produced by `ProvenanceLogger.emit(...)`.

```json
{
  "products": [
    {
      "product_id": "DP1.10022.001",
      "doi": "10.48443/...",
      "release": "RELEASE-2026",
      "attribution": "NEON (National Ecological Observatory Network)... CC BY 4.0"
    }
  ],
  "release_set": ["RELEASE-2026"],
  "sites": ["HARV"],
  "time_range": {"start": "2018-01-01", "end": "2022-12-31"},
  "external_sources": [
    {
      "name": "Daymet v4",
      "url": "https://daymet.ornl.gov/",
      "citation": "Thornton, M.M. et al. (2022). Daymet: Daily Surface Weather Data. ORNL DAAC.",
      "version": "v4"
    }
  ],
  "qc_excluded": [
    {
      "product_id": "DP1.10022.001",
      "flag_column": "sampleCondition",
      "reason": "sampleCondition != OK",
      "excluded_count": 42,
      "total_count": 1874
    }
  ],
  "qc_excluded_total": 42,
  "schemas_applied": ["BeetleBoutClean", "DaymetLeadUpWindow"],
  "code_hash": "sha256:...",
  "code_files_hashed": ["benchmarks/beetles_harv_daymet/run.py", ...],
  "attribution": ["NEON (National Ecological Observatory Network)... CC BY 4.0"],
  "notes": [
    "Window choice = 30-day lead-up; sensitivity run with 60-day window survives."
  ],
  "elapsed_s": 42.7
}
```

## Required fields

- `products` — at least one `ProductRef`
- `sites` — non-empty
- `time_range` — present
- `schemas_applied` — non-empty

Missing any of the above raises `ProvenanceError` and blocks the final answer.

## Optional but recommended

- `qc_excluded` — if the analysis involved any filtering
- `external_sources` — if any non-NEON data was used
- `notes` — window choice, sensitivity results, known caveats

## Where it goes

- Saved as `provenance.json` next to the run output.
- Embedded into the natural-language answer in a `<provenance>` block so the reader sees it inline.
