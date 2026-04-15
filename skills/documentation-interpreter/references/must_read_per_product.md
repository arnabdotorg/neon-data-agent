# Must-Read Docs Per Product

Curated primary-doc list for the most-requested NEON products. Document IDs are illustrative — the agent should call `scripts/fetch_doc.py --for-product` to get the authoritative list from the API at runtime.

| Product | Must-read docs |
|---|---|
| `DP1.10022.001` Ground beetles | Beetle user guide, TOS beetle protocol, beetle taxonomy QA ATBD |
| `DP1.10093.001` Ticks | Tick user guide, TOS tick protocol |
| `DP1.10003.001` Breeding landbird | Bird user guide, TOS bird protocol |
| `DP1.10055.001` Plant phenology | Phenology user guide, TOS phenology protocol |
| `DP1.00041.001` Soil temperature | Soil temp user guide, soil temp ATBD |
| `DP1.00094.001` Soil water content | Soil water user guide, soil water ATBD |
| `DP1.00006.001` Precipitation | Precipitation user guide, primary and secondary precip ATBD |
| `DP4.00200.001` Bundled eddy covariance | EC user guide, EC ATBD, flux footprint ATBD |
| `DP1.20288.001` Water quality | Water quality user guide, AIS sonde ATBD |
| `DP4.00130.001` Continuous discharge | Discharge user guide, stage-discharge ATBD |
| `DP3.30015.001` Ecosystem structure (CHM) | AOP lidar user guide, AOP ecosystem structure ATBD |
| `DP3.30006.001` Surface directional reflectance | AOP hyperspectral user guide, AOP spectrometer ATBD |

## Minimum reading rule

For any product the agent is about to analyze for the first time, read **at least the user guide** and record the digest in the `ProvenanceLogger`. For any product whose variables file the agent does not fully understand, read the ATBD as well.
