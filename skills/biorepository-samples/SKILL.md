---
name: biorepository-samples
description: Query the NEON Biorepository for physical samples — vouchers, tissues, DNA, occurrence records — and link digital NEON records to their physical counterparts. Use whenever a question requires genetics, definitive taxonomic ID, chemistry on tissue, or loan requests.
---

# Biorepository & Samples

NEON is not only a digital observatory — it ships physical specimens to curated repositories (primary: Arizona State University; partners: Georgia Southern, University of Michigan Biological Station, and others). This skill is the bridge from tabular records to physical samples.

## When to use

- Genetics or DNA barcoding questions.
- Disambiguating a taxonomic identification that is tentative in the digital record.
- Chemistry on tissue (C/N isotopes, trace metals, etc.).
- Loan or subsampling workflow preparation.

## Preconditions

- A NEON record with identifiers the Biorepository understands: `sampleID`, `uid`, `subsampleID`, or a taxonomic + bout key.

## Workflow

1. Query the Biorepository via `scripts/biorepo_search.py`, filtering by taxon, collection, or NEON sample ID.
2. Return a **Sample Card** per hit: `sampleID`, `catalogNumber`, `repository`, `availability`, `preservationMethod`, `linked_digital_product`.
3. If the user wants to request a loan, `scripts/loan_request_template.py` prints the metadata the Biorepository needs.
4. Record the Sample Card in the `ProvenanceLogger` notes; physical loans are not automatically requested.

## Scripts

- `scripts/biorepo_search.py` — search by taxon or sampleID.
- `scripts/loan_request_template.py` — emit the metadata block for a loan request.

## References

- `references/biorepository_endpoints.md` — public endpoints + search syntax.
- `references/linking_digital_to_physical.md` — how the ID chains between portal and biorepo.

## Failure modes

- **Sample not found.** Return empty; do not hallucinate a catalog number.
- **Partner repository (non-ASU).** Some samples live at partner institutions; the skill must redirect the user to the partner's process.
- **Loan requires paperwork.** The skill never submits a loan; it only prepares the metadata.

## Handoff

→ `provenance-reporter` (sample IDs become part of the output footer for any tissue-informed analysis)
