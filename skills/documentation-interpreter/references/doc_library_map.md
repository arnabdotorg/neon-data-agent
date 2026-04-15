# NEON Document Library Map

NEON's document library lives under `https://data.neonscience.org/documents/` and is accessed by the agent through `/documents/{docID}` via `neon-api-client`. Documents are categorized; knowing the category narrows the search dramatically.

## Categories

| Category | What it contains | ID pattern |
|---|---|---|
| **ATBD** (Algorithm Theoretical Basis Document) | How a variable is computed from raw measurements. Includes flag definitions. | `NEON.DOC.xxxxxx` |
| **Protocol** | Field and lab protocols for TOS and AOS products. Bout definitions live here. | `NEON.DOC.xxxxxx` |
| **User Guide** | Per-product guide summarizing what the data are and how to use them. Usually the first doc to read. | `NEON.DOC.xxxxxx` |
| **Quick Start Guide** | Shorter companion to the user guide. | `NEON.DOC.xxxxxx` |
| **Spatial Data** | Site and domain spatial metadata, plot layouts, AOP flight boxes. | `NEON.DOC.xxxxxx` |
| **Site Characterization** | Per-site reports on climate, soils, hydrology, disturbance history. | `NEON.DOC.xxxxxx` |
| **Science Design** | Long-form scientific rationale for a measurement family. | `NEON.DOC.xxxxxx` |
| **Data Notifications** | Current quality issues, product holds, discontinuations, corrections. | not a fixed ID — check the notifications page |

## Routing

Given a question type, read in this order:

1. **User Guide** (fastest orientation)
2. **Protocol** (if TOS/AOS — understand bout/trap semantics)
3. **ATBD** (if sensor/instrument — understand flag computation)
4. **Data Notifications** (always, before final analysis)

## Caching

Document digests are cached under `NEON_CACHE_DIR/doc_digests/{docID}.json` so multiple skills don't re-fetch the same PDF.
