# NEON ID Conventions

NEON's ID schemes are surprisingly consistent once you know the patterns. Decoding them correctly is the difference between a valid analysis and a nonsense one.

## Product codes — `DPn.mmmmm.xxx`

- `DP1` — Level 1 (raw/calibrated, minimally processed)
- `DP2` — Level 2 (per-variable, unit-corrected)
- `DP3` — Level 3 (spatially/temporally aggregated; AOP gridded products live here)
- `DP4` — Level 4 (bundled / derived; eddy covariance `DP4.00200.001` is here)
- `mmmmm` — five-digit product number
- `xxx` — revision/version (leading zeros)

## Site codes — 4 uppercase letters

Every site has a 4-letter code, e.g. `HARV` (Harvard Forest), `KONZ` (Konza Prairie), `BONA` (Caribou-Poker Creeks). Site codes are used throughout file names, API paths, and table columns.

## Domain codes — `Dnn`

Two-digit zero-padded domain number: `D01` through `D20`.

## Plot codes — `SITE_NNN`

Terrestrial plots are named `<SITE>_<NNN>` where `NNN` is a zero-padded plot number, e.g. `HARV_013`. Some products (e.g. phenology, beetles) expose the plot ID as a column; AOP products expose it as a location name rather than a column.

## `horizontalPosition` (HOR) and `verticalPosition` (VER)

These three-digit codes identify a sensor's position within a sampling array:

- For soil arrays, `horizontalPosition` indexes the soil plot (1–5) and `verticalPosition` indexes the depth level.
- For the tower, `horizontalPosition` is typically `000` and `verticalPosition` indexes the tower level.
- For aquatic sensors, `horizontalPosition` is typically `100` for upstream, `101` for downstream, etc.

**Always separate data by `horizontalPosition` and `verticalPosition` before aggregating.** Averaging across positions silently mixes ecological meanings.

## `locationID`

Fully qualified location string including site, plot, and HOR/VER. These are the join keys for spatial metadata.

## `namedLocation`

Human-readable location name. Useful for debugging; do not use as a join key.

## Bout identifiers

- `boutID` — unique identifier for a TOS sampling event.
- `eventID` — similar in aquatic observational products.
- Always carry `boutID` through your join — it is the unit of observation for bout-based products.

## Timestamps

- `collectDate` — when a TOS sample was physically collected.
- `startDateTime` / `endDateTime` — time interval for an instrumental measurement (usually UTC).
- `publicationDate` — when NEON published this record. Do **not** confuse with collection date.

## Decoding pitfalls

- Site code `TOOK` is a lake, not Toolik terrestrial (`TOOL`). Different product families, different domains are identical.
- `YELL` (Yellowstone terrestrial) is D12; its aquatic neighbor `BLDE` (Blacktail Deer Creek) is also D12 but a different site.
- `D04` contains two Puerto Rico sites; `D20` contains a Hawaiian site. Neither is "mainland tropical."
