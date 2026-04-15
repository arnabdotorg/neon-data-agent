# NEON Biorepository Endpoints

Primary portal: `https://biorepo.neonscience.org`

The Biorepository exposes a Symbiota-based portal with JSON endpoints under `/api/v2/` for programmatic queries. The agent's client uses these endpoints through `neon-api-client.get_json`, overriding the base URL.

## Useful endpoints

| Path | Purpose |
|---|---|
| `/api/v2/occurrence/search` | Query occurrence records by taxon, collection, date, sample ID |
| `/api/v2/occurrence/{id}` | Fetch one occurrence record |
| `/api/v2/collection` | List collections (voucher, tissue, DNA, environmental) |
| `/api/v2/taxonomy` | Taxonomic authority file |
| `/api/v2/checklist` | Curated checklists |

## Query patterns

```python
client.get_json("https://biorepo.neonscience.org/api/v2/occurrence/search?catalogNumber=NEON01234")
client.get_json("https://biorepo.neonscience.org/api/v2/occurrence/search?taxon=Carabus%20auratus&collectionCode=CAR")
```

## Linking conventions

- `sampleID` / `uid` on the NEON portal is the join key into Biorepository `catalogNumber`.
- Some products subsample — check both `sampleID` and `subsampleID`.
- Partner-curated samples are flagged with an `institutionCode` that is not `NEON`.

## What the skill must not do

- Never scrape the HTML portal — the JSON API exists for a reason.
- Never fabricate a `catalogNumber` from a taxon name.
- Never treat a missing physical sample as a digital-record failure; they are complementary.
