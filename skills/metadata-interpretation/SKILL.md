---
name: metadata-interpretation
description: Decode NEON's ID conventions, column semantics, quality flags, and spatial/temporal fields. Use whenever the agent encounters an unfamiliar column, sees a cryptic ID like DP1.10022.001 or horizontalPosition=540, or needs to understand the lineage of a variable before analyzing it.
---

# Metadata Interpretation

NEON is metadata-heavy by design. Every product ships with a **variables file** that explains each column: type, units, description, QA relationship, and collection/processing lineage. This skill is the Librarian's second-in-command — it turns those metadata files into machine-usable facts.

## When to use

- A dataframe has been stacked and the agent needs to know what `horizontalPosition`, `finalQF`, or `siteID` mean in this product's context.
- The user asks "what does this column actually measure?"
- Before writing a pandera schema: inspect the variables file first.

## Preconditions

- Either a stacked NEON product (with the variables file attached) or a product ID from which to fetch the variables file.

## Workflow

1. Locate the variables file: `stacking.StackResult.variables`, or fetch it via `neon-api-client` if only a product ID is known.
2. Parse it into a `VariablesTable` (one row per column) carrying `fieldName`, `description`, `dataType`, `units`, `downloadPkg`, `pubFormat`, and any QA relationships.
3. Apply `references/id_conventions.md` to decode common ID fields (`siteID`, `domainID`, `plotID`, `horizontalPosition`, `verticalPosition`, `locationID`).
4. Apply `references/qa_flag_relationships.md` to identify which columns carry which quality flags.
5. Return a structured **Metadata Card** for the product: columns, types, units, and a short "how to use" for each.

## Scripts

- `scripts/parse_variables_file.py` — parse the variables CSV into a list of column descriptors.
- `scripts/decode_ids.py` — decode a single NEON ID string into its parts.

## References

- `references/id_conventions.md` — NEON ID schemes (product codes, site codes, plot IDs, locations).
- `references/qa_flag_relationships.md` — how `finalQF`, `algQF`, `sciRvwQF` relate to value columns.
- `references/time_fields.md` — start/end/record-level timestamp fields and tz handling.

## Failure modes

- **Missing variables file.** Refuse to proceed; tell the user the product download was incomplete.
- **Unknown field.** Surface it to the user with a note, do not silently drop it.

## Handoff

→ `schema-validation` (write a pandera contract informed by the variables file)
→ `qa-qc-guardian` (apply the correct flag columns)
