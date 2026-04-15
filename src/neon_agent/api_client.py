"""Single entry point for all network access to NEON.

Every skill that touches the network goes through this client. It owns:

- NEON API token injection from the environment (never hardcoded)
- CC BY attribution header so NEON can track usage and we stay compliant
- Retry with exponential backoff
- Usage logging (written to the ProvenanceLogger)
- On-disk caching keyed by URL for expensive product-catalog lookups
"""

from __future__ import annotations

import hashlib
import json
import logging
import os
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import requests

log = logging.getLogger(__name__)

NEON_BASE_URL = "https://data.neonscience.org/api/v0"
DEFAULT_USER_AGENT = "neon-agent-skills/0.1 (+https://github.com/neon-agent-skills)"
ATTRIBUTION = "NEON data used under CC BY 4.0. See https://www.neonscience.org/about/about-data"


@dataclass
class UsageRecord:
    url: str
    status: int
    bytes_returned: int
    elapsed_s: float
    timestamp: float


@dataclass
class NeonApiClient:
    token: str | None = None
    base_url: str = NEON_BASE_URL
    cache_dir: Path | None = None
    max_retries: int = 4
    backoff_base: float = 0.8
    usage: list[UsageRecord] = field(default_factory=list)

    @classmethod
    def from_env(cls, cache_dir: str | Path | None = None) -> NeonApiClient:
        token = os.environ.get("NEON_TOKEN")
        if not token or token == "REPLACE_ME":
            log.warning(
                "NEON_TOKEN is not set. Anonymous access still works today, "
                "but will stop working in June 2026 under the CC BY transition."
            )
            token = None
        cache = Path(cache_dir or os.environ.get("NEON_CACHE_DIR", ".neon_cache"))
        cache.mkdir(parents=True, exist_ok=True)
        return cls(token=token, cache_dir=cache)

    def _headers(self) -> dict[str, str]:
        h = {
            "User-Agent": DEFAULT_USER_AGENT,
            "Accept": "application/json",
            "X-Attribution": ATTRIBUTION,
        }
        if self.token:
            h["X-API-Token"] = self.token
        return h

    def _cache_path(self, url: str) -> Path | None:
        if not self.cache_dir:
            return None
        key = hashlib.sha256(url.encode()).hexdigest()[:24]
        return self.cache_dir / f"api_{key}.json"

    def get_json(self, path: str, *, use_cache: bool = True) -> dict[str, Any]:
        url = path if path.startswith("http") else f"{self.base_url}/{path.lstrip('/')}"
        cache_path = self._cache_path(url) if use_cache else None
        if cache_path and cache_path.exists():
            log.debug("cache hit: %s", url)
            return json.loads(cache_path.read_text())

        last_exc: Exception | None = None
        for attempt in range(self.max_retries):
            started = time.monotonic()
            try:
                resp = requests.get(url, headers=self._headers(), timeout=60)
                elapsed = time.monotonic() - started
                self.usage.append(
                    UsageRecord(
                        url=url,
                        status=resp.status_code,
                        bytes_returned=len(resp.content),
                        elapsed_s=elapsed,
                        timestamp=time.time(),
                    )
                )
                if resp.status_code == 429 or 500 <= resp.status_code < 600:
                    raise requests.HTTPError(f"transient {resp.status_code}", response=resp)
                resp.raise_for_status()
                data = resp.json()
                if cache_path:
                    cache_path.write_text(json.dumps(data))
                return data
            except (requests.RequestException, ValueError) as exc:
                last_exc = exc
                sleep_s = self.backoff_base * (2**attempt)
                log.warning("GET %s failed (%s); retrying in %.1fs", url, exc, sleep_s)
                time.sleep(sleep_s)

        raise RuntimeError(f"GET {url} failed after {self.max_retries} retries: {last_exc}")

    # Convenience endpoints
    def list_products(self) -> list[dict[str, Any]]:
        return self.get_json("products")["data"]

    def get_product(self, product_id: str) -> dict[str, Any]:
        return self.get_json(f"products/{product_id}")["data"]

    def list_sites(self) -> list[dict[str, Any]]:
        return self.get_json("sites")["data"]

    def get_site(self, site_code: str) -> dict[str, Any]:
        return self.get_json(f"sites/{site_code}")["data"]

    def get_release(self, release_tag: str) -> dict[str, Any]:
        return self.get_json(f"releases/{release_tag}")["data"]
