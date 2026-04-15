# NEON Collection Systems

NEON organizes its data collection into five systems. Skills and ecologists must know which system a question belongs to, because cadence, spatial grain, processing, and QA logic differ across them.

## TIS — Terrestrial Instrument System
Automated sensors on towers and in soil arrays. Examples: eddy covariance flux, soil temperature/moisture profiles, precipitation, 2D wind, net radiation. Cadence: sub-hourly to 30-minute. Products are sensor streams with strong QA/QC metadata.

## TOS — Terrestrial Organismal System
Human field observations and sampling on standardized plots. Examples: ground beetle pitfall trapping (bouts), small mammal box trapping, plant phenology, vegetation structure, foliar chemistry, ticks, birds, mosquitoes. Cadence: bout-based (discrete sampling windows) to annual. Row-level join with sensor data is almost always wrong — aggregate sensor data into bout windows first.

## AIS — Aquatic Instrument System
Automated aquatic sensors. Examples: stream/lake/river temperature, dissolved oxygen, conductance, pH, turbidity, discharge, chlorophyll-a fluorescence. Cadence: sub-hourly. Often co-located with AOS sites.

## AOS — Aquatic Observational System
Field-collected aquatic samples and observations. Examples: macroinvertebrate community, periphyton, zooplankton, fish, aquatic plants, water chemistry grab samples. Cadence: periodic field bouts tied to water-year phenology.

## AOP — Airborne Observation Platform
Annual (where funded) airborne surveys at each terrestrial site. Examples: hyperspectral imagery (HDF5), LiDAR point clouds and derived canopy height / DEM / DTM (GeoTIFF), high-resolution RGB. Spatial grain: 1 m to 10 m. Temporal grain: per flight campaign (annual or less frequent).

## System → skill routing hints

| Question type | System | Typical skills |
|---|---|---|
| Carbon/water flux, energy balance | TIS | `neon-ingestion-stacker`, `qa-qc-guardian`, `statistical-workflows` |
| Beetles, ticks, mammals, phenology | TOS | `neon-ingestion-stacker`, `spatiotemporal-join-planner`, `cross-repo-federation` |
| Stream discharge, water chemistry | AIS/AOS | `neon-ingestion-stacker`, `qa-qc-guardian` |
| Canopy height, hyperspectral, lidar | AOP | `remote-sensing-aop` |
| Genetics, specimens, tissues | Biorepository | `biorepository-samples` |

## Cross-system warnings

- **Never row-merge TOS bouts with TIS sensor streams.** Aggregate TIS into bout lead-up windows.
- **AOP is annual.** Do not expect weekly canopy-height updates.
- **AIS gauges vs USGS gauges.** They measure the same thing but may differ in calibration/placement; federation requires `cross-repo-federation`.
