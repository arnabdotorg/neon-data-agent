---
name: neon-api-client
description: The single authenticated gateway to the NEON REST/GraphQL API. Handles the NEON_TOKEN, CC BY attribution header, retry/backoff, and usage logging. Every skill that touches NEON over the network does so through this skill — never via bare requests.get.
---

# NEON API Client

All network traffic to `data.neonscience.org` flows through this skill. It wraps `src/neon_agent/api_client.NeonApiClient`, which owns token handling, retries, and the usage log that feeds `provenance-reporter`.

## When to use

- Any skill that needs to fetch product metadata, site catalogs, release manifests, or sample records from NEON's public API.
- Before `neon-ingestion-stacker` is called (to confirm the product exists in the selected release).

## Preconditions

- `NEON_TOKEN` is set in the environment (read from `.env`). If unset, anonymous access still works today but will be denied after the June 2026 transition — the client will log a warning.

## Workflow

1. Load the client with `NeonApiClient.from_env()` (reads `NEON_TOKEN`, sets up cache).
2. Call the endpoint-specific method (`list_products`, `get_product`, `list_sites`, `get_site`, `get_release`) or the generic `get_json(path)`.
3. Every call is retried on 429 and 5xx with exponential backoff.
4. Every call appends a `UsageRecord` to `client.usage`; scripts downstream can hand this to the `ProvenanceLogger`.
5. Results are cached on disk under `NEON_CACHE_DIR` keyed by URL hash, so reruns are free.

## Scripts

- `scripts/probe.py` — `--self-test` validates headers and offline behavior; a live probe against `list_sites` is available with `--live`.

## References

- `references/endpoints.md` — the REST endpoints the client knows about, with example response shapes.
- `references/rate_limits.md` — current NEON rate-limit guidance and the retry policy.

## Failure modes

- **Missing token after June 2026.** Raise and stop; the agent must ask the user for a token.
- **Persistent 5xx after retries.** Raise `RuntimeError`; the calling skill must decide whether to fall back to offline references.
- **Cache corruption.** Detected by failing JSON parse; the bad file is deleted and the call is retried live.

## Handoff

→ `product-discovery` (consumes `list_products`, `get_product`)
→ `repository-cartography` (consumes `list_sites`, `get_site`)
→ `documentation-interpreter` (consumes `/documents/...` endpoints)
