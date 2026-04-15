# Writing a new product-specific schema

When the agent encounters a NEON product that has no schema in `neon_agent.schemas`, add one. Do not silently run without validation.

## Minimum checklist

1. Read the product's **variables file** (via `metadata-interpretation`).
2. Read the user guide's "how to use" section.
3. Create a new `DataFrameModel` in `src/neon_agent/schemas.py`:

```python
class MyProductClean(pa.DataFrameModel):
    siteID: Series[str] = pa.Field(str_matches=r"^[A-Z]{4}$")
    domainID: Series[str] = pa.Field(str_matches=r"^D\d{2}$")
    collectDate: Series[pd.Timestamp]
    someColumn: Series[float] = pa.Field(ge=0)          # units from variables file
    finalQF: Series[int] = pa.Field(isin=[0])

    class Config:
        strict = False
        coerce = True
```

4. Reference it from the product-specific skill (or from the generic ingestion flow).
5. Add an entry to `contract_catalog.md` describing it.

## Field choices

- Use `str_matches=` for ID fields with a known shape.
- Use `ge=` / `le=` for numeric bounds from the variables file.
- Use `isin=` for categorical fields.
- Use `nullable=True` only when NEON explicitly marks the field nullable.

## Do not

- Do not add `finalQF` as `nullable=True`. If the flag is missing, the record is ambiguous and should not pass.
- Do not weaken a schema just to make a failing test pass — fix the upstream data.
- Do not create an `Optional` schema that accepts both clean and flagged rows. Split into two schemas if you need to represent both states.
