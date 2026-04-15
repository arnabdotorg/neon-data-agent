# NEON REST endpoints (subset used by the agent)

Base URL: `https://data.neonscience.org/api/v0`

| Path | Purpose | Client method |
|---|---|---|
| `/products` | List all NEON data products | `list_products()` |
| `/products/{productCode}` | Get metadata + site availability for one product | `get_product(productCode)` |
| `/sites` | List all NEON field sites | `list_sites()` |
| `/sites/{siteCode}` | Get one site's products and months | `get_site(siteCode)` |
| `/releases/{release}` | Get release manifest (DOIs, included products, excluded list) | `get_release(release)` |
| `/data/{productCode}/{siteCode}/{YYYY-MM}` | List file URLs for a site-month | `get_json(path)` |
| `/documents/{docID}` | Retrieve a document by ID | used by `documentation-interpreter` |
| `/samples/...` | Biorepository sample records | used by `biorepository-samples` |

## Example response shapes

### `GET /products/DP1.10022.001`

```json
{
  "data": {
    "productCode": "DP1.10022.001",
    "productName": "Ground beetles sampled from pitfall traps",
    "productScienceTeam": "TOS",
    "themes": ["Organisms, Populations, and Communities"],
    "siteCodes": [
      {
        "siteCode": "HARV",
        "availableMonths": ["2014-06", "2014-07", ...],
        "availableDataUrls": ["https://..."]
      }
    ],
    "keywords": ["carabidae", "pitfall", "beetle"],
    "doi": "10.48443/..."
  }
}
```

### `GET /sites/HARV`

```json
{
  "data": {
    "siteCode": "HARV",
    "siteName": "Harvard Forest",
    "siteDescription": "...",
    "siteType": "CORE",
    "domainCode": "D01",
    "stateCode": "MA",
    "siteLatitude": 42.5369,
    "siteLongitude": -72.1727,
    "dataProducts": [{"dataProductCode": "DP1.10022.001", ...}]
  }
}
```

## Notes

- The `availableMonths` array is the ground truth for temporal coverage — the `coverage-planner` skill consumes it directly.
- `siteCodes[*].availableDataUrls` is the path `neon-ingestion-stacker` resolves; we do not hand-build URLs.
- All responses are cached under `NEON_CACHE_DIR` by the client.
