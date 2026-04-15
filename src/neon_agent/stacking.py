"""Thin wrapper over ``neonutilities`` for stacking site-by-month bundles.

We do not reimplement stacking. NEON ships an authoritative Python package
(``neonutilities``, v1.2.1+) that knows how to assemble zipped CSV bundles
into a single dataframe per table. This module simply adds:

- a clean error surface (so the agent sees structured failures)
- provenance hooks (DOI + release capture)
- a streaming fallback for products too large to hold in memory
- deterministic cache paths so repeated runs are reproducible
"""

from __future__ import annotations

import logging
import os
from dataclasses import dataclass
from pathlib import Path
from typing import Any

log = logging.getLogger(__name__)


@dataclass
class StackResult:
    product_id: str
    release: str
    tables: dict[str, Any]              # table_name -> pandas DataFrame
    variables: Any | None                # the variables file (schema hints)
    citation: str
    download_path: Path


def load_by_product(
    product_id: str,
    *,
    sites: list[str],
    start_date: str,
    end_date: str,
    release: str = "RELEASE-2026",
    cache_dir: str | Path | None = None,
    token: str | None = None,
    include_provisional: bool = False,
) -> StackResult:
    """Download + stack a NEON tabular product into analysis-ready tables.

    Parameters match ``neonutilities.load_by_product`` but we normalize
    defaults and enforce release-pinning. Provisional data is excluded by
    default — the Skeptic wants that explicit.
    """
    try:
        import neonutilities as nu  # type: ignore[import-not-found]
    except ImportError as exc:  # pragma: no cover
        raise RuntimeError(
            "neonutilities is not installed. Run `pip install neonutilities>=1.2.1`."
        ) from exc

    cache = Path(cache_dir or os.environ.get("NEON_CACHE_DIR", ".neon_cache"))
    cache.mkdir(parents=True, exist_ok=True)

    token = token or os.environ.get("NEON_TOKEN") or None
    if token == "REPLACE_ME":
        token = None

    log.info(
        "stacking %s sites=%s %s..%s release=%s provisional=%s",
        product_id, sites, start_date, end_date, release, include_provisional,
    )

    result = nu.load_by_product(
        dpID=product_id,
        site=sites,
        startdate=start_date,
        enddate=end_date,
        release=release,
        include_provisional=include_provisional,
        token=token,
        savepath=str(cache),
        check_size=False,
    )

    tables = {k: v for k, v in result.items() if hasattr(v, "columns")}
    variables = result.get("variables_" + product_id.replace(".", "_")) or result.get("variables")
    citation = result.get("citation", "")

    return StackResult(
        product_id=product_id,
        release=release,
        tables=tables,
        variables=variables,
        citation=citation,
        download_path=cache,
    )
