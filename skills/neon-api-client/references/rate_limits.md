# NEON API rate limits and retry policy

## NEON guidance

NEON publishes informal rate-limit guidance rather than hard published quotas. The policy below is the client's implemented contract:

- **Concurrency**: serialize requests per host. Do not launch more than 2 concurrent requests to `data.neonscience.org` from one agent.
- **Retries**: up to 4 attempts on 429 and 5xx, with exponential backoff starting at 0.8 s and doubling (0.8 / 1.6 / 3.2 / 6.4 s).
- **Backoff ceiling**: capped at 10 s per attempt in client code.
- **Abandon**: after 4 retries, raise `RuntimeError` so the calling skill can decide whether to use offline references.
- **Cache**: all GET responses are cached on disk under `NEON_CACHE_DIR`. Reruns of the same session hit the cache and never burn quota.

## Attribution

Every request includes an `X-Attribution` header identifying the agent and declaring CC BY usage. This is not a NEON-required header, but it is a good-citizen practice and makes the agent's traffic identifiable in NEON's access logs.

## User-Agent

`neon-agent-skills/0.1 (+https://github.com/neon-agent-skills)` — update for your fork if you publish one.

## Cache-friendliness

- Product metadata changes only with a new release — safe to cache for the life of a release.
- Site metadata is essentially static — safe to cache indefinitely.
- `availableMonths` arrays shift as new months publish — consider `use_cache=False` for the coverage planner if freshness matters.
