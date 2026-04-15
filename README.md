# neon-agent-skills

A Claude Skills repository that turns a Claude Agent SDK (Python) runtime into a disciplined autonomous ecological analyst for the **National Ecological Observatory Network (NEON)**.

The agent operates under a single mandate: **"Good Data for Good Science."**

## The four directives

1. **Metadata First** — inspect manifests, user guides, ATBDs, and the release manifest before touching raw files.
2. **Strict QA/QC** — honor `Final Quality Flag` values; never silently average over flagged intervals.
3. **Spatiotemporal Integrity** — align CRS and temporal windows explicitly before any join, especially when fusing with external repositories.
4. **Reproducibility** — every output carries product DOIs, release version (e.g. `RELEASE-2026`), exclusion log, and the code that produced it.

## Four personas, one agent

Every task routes through four perspectives before execution:

- **Librarian** — knows releases, products, sites, protocols, docs, and sample portals.
- **Data Engineer** — fetches, stacks, normalizes, and validates.
- **Ecologist** — picks the right scale, cadence, and ecological unit; flags meaningless joins.
- **Skeptic** — tries to invalidate the join. Runs the hard gates.

See `SYSTEM_PROMPT.md` for the full contract, and `personas/` for the individual briefs.

## Repository layout

```
neon-agent-skills/
├── SYSTEM_PROMPT.md          # Good Data mandate + persona routing (agent system prompt)
├── src/neon_agent/           # thin shared Python library (imported by skill scripts)
├── skills/                   # 17 Claude Skills (SKILL.md + scripts/ + references/)
├── personas/                 # Librarian / Data Engineer / Ecologist / Skeptic briefs
├── benchmarks/               # end-to-end acceptance tests
└── tests/                    # unit + integration tests
```

## The 17 skills

**Access layer**
- `repository-cartography` — mental map of NEON (domains, sites, systems, releases)
- `product-discovery` — plain-English → ranked product IDs + availability
- `neon-api-client` — authenticated REST/GraphQL, retry, CC BY attribution

**Data layer**
- `metadata-interpretation` — IDs, levels, horizontalPosition, timestamps, taxonomy
- `documentation-interpreter` — ATBDs, protocols, user guides on demand
- `neon-ingestion-stacker` — site-month bundles via `neonutilities`
- `remote-sensing-aop` — HDF5, GeoTIFF, lidar, GEE push-down
- `schema-validation` — `pandera` gates between ingestion and analysis

**Scientific layer**
- `qa-qc-guardian` — Final Quality Flag, sensor calibration, science review
- `coverage-planner` — site × time × product overlap before download
- `spatiotemporal-join-planner` — CRS + cadence alignment, lead-up windows
- `cross-repo-federation` — Daymet, GEE, GBIF, USGS NWIS, Ameriflux, BOLD
- `biorepository-samples` — NEON Biorepository vouchers, tissues, occurrences
- `forecasting-efi` — EFI-NEON Forecasting Challenge scaffolds + scoring
- `statistical-workflows` — EDA, uncertainty, trends, hierarchical models

**Reasoning layer**
- `provenance-reporter` — mandatory output footer (DOIs, release, flags, code hash)
- `ecological-hypothesis-evaluator` — reflection loop. On any typed error or poor fit, converts diagnostics into a minimal, single-axis recovery plan and enforces a 3-attempt budget before clean termination.

## Quickstart

### 1. One-time setup

```bash
cp .env.example .env              # then edit: AGENT_SDK_KEY=..., NEON_TOKEN=...
pip install -e ".[dev]"           # neonutilities, pandera, geopandas, pytest, etc.
```

### 2. Smoke-check everything imports

```bash
neon-agent self-check             # or: python -m neon_agent.cli self-check
pytest tests/unit                 # hard gates, CRS, windows, provenance, reflection loop
```

### 3. Run the v1 acceptance benchmark

```bash
python benchmarks/beetles_harv_daymet/run.py              # synthetic, offline
python benchmarks/beetles_harv_daymet/run.py --live       # hits NEON + Daymet
python benchmarks/beetles_harv_daymet/eval.py             # scores the run
```

Outputs land in `benchmarks/beetles_harv_daymet/out/` — `answer.md`, `provenance.json`, the stacked/fused parquets, and the QA audit.

### 4. Wire the skills into a Claude Agent SDK loop

```python
from claude_agent_sdk import Agent
from pathlib import Path

agent = Agent(
    system_prompt=Path("SYSTEM_PROMPT.md").read_text(),
    skills_dir=Path("skills"),    # all 17 skills loaded with progressive disclosure
)

result = agent.run(
    "What is the relationship between 30-day cumulative precipitation "
    "and ground beetle abundance at HARV from 2018 to 2022?"
)
print(result.answer)
print(result.provenance)          # DOIs, release, exclusions, code hash
```

The agent picks up `AGENT_SDK_KEY` from `.env`; skills pick up `NEON_TOKEN`.

## The mental model

- **`SYSTEM_PROMPT.md`** — the contract. Good Data mandate + Librarian/Engineer/Ecologist/Skeptic routing.
- **`skills/`** — 17 playbooks the model invokes by name. Each has a tight `description` + bundled `scripts/` and `references/`. Progressive disclosure means only the description is loaded until a skill fires.
- **`src/neon_agent/`** — the shared Python library skills import from. One implementation, many callers. Skills stay thin and instructional.
- **`personas/`** — the four reasoning perspectives routed through `SYSTEM_PROMPT.md`.
- **`benchmarks/`** — acceptance tests. The beetles-HARV-Daymet run is the v1 gate.
- **Reflection loop** — on any typed error (`ValidationError`, `QCError`, `CoverageError`, `ProvenanceError`) or poor model fit, `ecological-hypothesis-evaluator` fires, classifies the failure, and routes back to the right upstream skill with a single-axis fix. Capped at 3 attempts before clean termination.

## Common commands

```bash
# Run any skill's built-in self-test
PYTHONPATH=src python3 skills/<name>/scripts/<script>.py --self-test

# Search NEON products live
PYTHONPATH=src python3 skills/product-discovery/scripts/search_products.py "ground beetle"

# Probe the NEON API client
PYTHONPATH=src python3 skills/neon-api-client/scripts/probe.py --live

# Pre-flight a coverage check before a download
PYTHONPATH=src python3 skills/coverage-planner/scripts/overlap_matrix.py \
    --products DP1.10022.001 --sites HARV --start 2018-01 --end 2022-12

# Validate a parquet file against a named schema
PYTHONPATH=src python3 skills/schema-validation/scripts/validate.py \
    --file data.parquet --schema BeetleBoutClean
```

## Is Claude the only way to run this?

No. Claude Agent SDK is the intended runtime, but the repo has three portable layers underneath that work without Claude at all.

### 1. Pure Python library (`src/neon_agent/`)

Standalone. Import from a notebook, a Dagster pipeline, a Flask app, a cron job — zero Claude dependency. This is where all the real logic lives.

```python
from neon_agent.stacking import load_by_product
from neon_agent.schemas import BeetleBoutClean, enforce
from neon_agent.windows import build_lead_up_windows
from neon_agent.provenance import ProvenanceLogger
```

### 2. Skill scripts as CLIs (`skills/*/scripts/*.py`)

Every script has an argparse interface. Call them from bash, Make, Snakemake, Airflow, Prefect — anything that runs subprocesses.

```bash
python skills/product-discovery/scripts/search_products.py "ground beetle"
python skills/coverage-planner/scripts/overlap_matrix.py \
    --products DP1.10022.001 --sites HARV --start 2018-01 --end 2022-12
python skills/schema-validation/scripts/validate.py \
    --file data.parquet --schema BeetleBoutClean
```

### 3. The benchmark (`benchmarks/beetles_harv_daymet/run.py`)

A pure-Python reference pipeline. No LLM involved. It's the canonical example of what the agent should produce.

### What *is* Claude-specific

Only the **orchestration contract** — `SYSTEM_PROMPT.md` plus the SKILL.md frontmatter format. Those tell Claude *which skill to invoke when*. Other frameworks need a thin adapter:

| Framework | How to adapt |
|---|---|
| **LangGraph / LangChain / CrewAI** | Write a loader that reads each `SKILL.md`, extracts `name` + `description`, and registers the scripts as tools. ~50 lines. |
| **OpenAI Assistants / function calling** | Same idea — each skill becomes a tool whose description is the SKILL.md frontmatter. |
| **Pure Python loop** | Skip the LLM entirely. Import the library, call the scripts directly. The benchmark shows how. |
| **MCP server** | Wrap `src/neon_agent/` as an MCP server; any MCP-compatible client consumes it. |

The reason the repo uses Claude Skills format specifically: progressive disclosure (only descriptions loaded until a skill fires), built-in runtime support in Claude Code and Claude Agent SDK, no adapter needed.

## Key rule

> **Never return a final answer without `provenance-reporter`.**

It raises `ProvenanceError` if any required field is missing — products, sites, time range, or schemas applied. That exception is the safety net: if the agent tries to ship an untraceable result, the run stops and the reflection loop kicks in. Every final answer carries a complete footer with NEON DOIs, release tag, excluded-record log, schemas applied, external citations, CC BY attribution, and a sha256 code hash.

## Authentication

Two tokens live in `.env` (gitignored):

- `AGENT_SDK_KEY` — Claude Agent SDK key (consumed by the runtime, never by a skill)
- `NEON_TOKEN` — NEON API token. Required from June 2026 when NEON moves to account-only access under CC BY. `neon-api-client` is the single place this token is read.

Never paste keys into chat with an agent. Never commit `.env`.

## License

The skills repository is licensed under **Apache License 2.0** (see `LICENSE`).

Note that this license covers the *code and documentation in this repository*. Data products consumed by the agent (NEON, Daymet, GBIF, USGS, MODIS/Landsat via GEE, Ameriflux, etc.) are each licensed by their respective providers. Every agent output includes attribution strings for every data product consumed — NEON moves from CC0 to CC BY 4.0 in June 2026, and the agent honors that from day one.
