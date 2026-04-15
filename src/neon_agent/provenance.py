"""ProvenanceLogger — the backbone of the Reproducibility directive.

Every skill that touches data calls into this logger. The final answer
must carry a provenance footer produced by :meth:`ProvenanceLogger.emit`;
if any required field is missing, :class:`ProvenanceError` is raised so
the agent cannot silently ship an untraceable result.
"""

from __future__ import annotations

import hashlib
import json
import time
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Any

from neon_agent.errors import ProvenanceError


@dataclass
class ProductRef:
    product_id: str        # e.g. DP1.10022.001
    doi: str | None         # populated from the release manifest
    release: str            # e.g. RELEASE-2026
    attribution: str        # CC BY attribution string from NEON docs


@dataclass
class ExternalSourceRef:
    name: str               # e.g. "Daymet v4"
    url: str
    citation: str
    version: str | None = None


@dataclass
class QCExclusion:
    product_id: str
    flag_column: str
    reason: str
    excluded_count: int
    total_count: int


@dataclass
class ProvenanceLogger:
    products: list[ProductRef] = field(default_factory=list)
    external_sources: list[ExternalSourceRef] = field(default_factory=list)
    sites: list[str] = field(default_factory=list)
    time_range: tuple[str, str] | None = None
    qc_excluded: list[QCExclusion] = field(default_factory=list)
    schemas_applied: list[str] = field(default_factory=list)
    code_files_hashed: list[str] = field(default_factory=list)
    notes: list[str] = field(default_factory=list)
    started_at: float = field(default_factory=time.time)

    # ---- recorders ---------------------------------------------------

    def record_product(self, ref: ProductRef) -> None:
        if ref.product_id not in {p.product_id for p in self.products}:
            self.products.append(ref)

    def record_external(self, ref: ExternalSourceRef) -> None:
        self.external_sources.append(ref)

    def record_sites(self, sites: list[str]) -> None:
        for s in sites:
            if s not in self.sites:
                self.sites.append(s)

    def record_time_range(self, start: str, end: str) -> None:
        self.time_range = (start, end)

    def record_exclusion(self, ex: QCExclusion) -> None:
        self.qc_excluded.append(ex)

    def record_schema(self, name: str) -> None:
        if name not in self.schemas_applied:
            self.schemas_applied.append(name)

    def hash_code(self, paths: list[Path]) -> str:
        h = hashlib.sha256()
        for p in sorted(paths):
            if not p.exists():
                continue
            h.update(p.read_bytes())
            self.code_files_hashed.append(str(p))
        return h.hexdigest()

    def note(self, msg: str) -> None:
        self.notes.append(msg)

    # ---- output ------------------------------------------------------

    def _validate(self) -> list[str]:
        missing: list[str] = []
        if not self.products:
            missing.append("products")
        if not self.sites:
            missing.append("sites")
        if self.time_range is None:
            missing.append("time_range")
        if not self.schemas_applied:
            missing.append("schemas_applied")
        return missing

    def emit(self, code_hash: str | None = None) -> dict[str, Any]:
        missing = self._validate()
        if missing:
            raise ProvenanceError(missing_fields=missing)
        return {
            "products": [asdict(p) for p in self.products],
            "release_set": sorted({p.release for p in self.products}),
            "sites": self.sites,
            "time_range": {"start": self.time_range[0], "end": self.time_range[1]},
            "external_sources": [asdict(e) for e in self.external_sources],
            "qc_excluded": [asdict(x) for x in self.qc_excluded],
            "qc_excluded_total": sum(x.excluded_count for x in self.qc_excluded),
            "schemas_applied": self.schemas_applied,
            "code_hash": code_hash,
            "code_files_hashed": self.code_files_hashed,
            "attribution": [p.attribution for p in self.products],
            "notes": self.notes,
            "elapsed_s": time.time() - self.started_at,
        }

    def emit_json(self, path: str | Path, code_hash: str | None = None) -> None:
        Path(path).write_text(json.dumps(self.emit(code_hash=code_hash), indent=2))
