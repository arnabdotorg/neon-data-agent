# Linking Digital Records to Physical Samples

## The chain

```
NEON portal record (bet_expertTaxonomistIDProcessed)
  │  sampleID, subsampleID, associatedLabSamples
  ▼
NEON Biorepository catalog (Symbiota)
  │  catalogNumber, institutionCode
  ▼
Physical specimen / tissue / DNA extract
```

## Products that have strong sample chains

- **Ground beetles** (`DP1.10022.001`) — pinned vouchers and DNA-extractable tissue.
- **Small mammals** (`DP1.10072.001`) — tissue for genetics, ectoparasite vials.
- **Ticks** (`DP1.10093.001`) — pathogen-testing samples.
- **Aquatic macroinvertebrates** (`DP1.20120.001`) — curated vouchers.
- **Plant herbarium** — vouchers from vegetation structure campaigns.
- **Soil megapit / archive** — chemistry-ready archived soil samples.

## Watch for

- **Expert taxonomist ID ≠ field ID.** The expertTaxonomist table is the one the Biorepository aligns with.
- **Loans for destructive analysis** (DNA extraction, chemistry) require explicit approval — the skill prepares the request but never submits it.
- **Partner repositories** have different terms — always confirm `institutionCode` before planning tissue work.
