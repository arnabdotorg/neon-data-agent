# External Repository Catalog

| Source | What it is | Auth | Typical use | Citation string |
|---|---|---|---|---|
| **Daymet v4** | Daily gridded weather over North America, 1 km | None | Precip, tmin, tmax, VPD as bout lead-up windows | "Thornton, M.M. et al. (2022). Daymet: Daily Surface Weather Data. ORNL DAAC." |
| **USGS NWIS** | National water information (stream gauges, groundwater) | None | Discharge, stage, water quality cross-reference | "U.S. Geological Survey, National Water Information System (USGS Water Data for the Nation)." |
| **GBIF** | Global biodiversity occurrence records | API key optional | Sanity-check NEON taxa distributions; external occurrence fusion | "GBIF.org (<year>) GBIF Occurrence Download <DOI>" |
| **MODIS via GEE** | NDVI, EVI, LST, land cover | Earth Engine service account | Continental NDVI at NEON plots | "DAAC product citation via GEE; MODIS/006/MOD13Q1" |
| **Landsat via GEE** | Surface reflectance, derivatives | Earth Engine service account | Historical NDVI, disturbance | "USGS Landsat Collection 2 Level 2" |
| **Ameriflux** | Ecosystem flux tower network | Ameriflux data use policy | NEON EC cross-check | "Ameriflux data product user guide" |
| **BOLD** | DNA barcode reference library | None | Link NEON specimen to a barcode record | "Ratnasingham S, Hebert PDN (2007). BOLD: The Barcode of Life Data System" |
| **DataONE** | Federated ecology data network | None | Discover complementary datasets | "The DataONE Federation" |

## Per-source pitfalls

- **Daymet** excludes Alaska and Hawaii in v4. D18/D19/D20 analyses need alternate sources (e.g. ERA5-Land).
- **USGS NWIS** gauges may be far from the NEON aquatic site they nominally match. Always compute the distance and record it.
- **GBIF** occurrence records include lots of iNaturalist observations with meter-scale coordinate uncertainty. Check `coordinateUncertaintyInMeters`.
- **MODIS** NDVI is 16-day composites at 250 m — not a plot-scale instrument. Aggregate carefully.
- **Ameriflux** has its own quality flags and gap-fills. Do not silently compare with NEON EC without aligning the flag conventions.
