"""Structured errors raised by the skill scripts.

The Skeptic persona relies on these: when a gate fails, the agent receives a
typed exception it must reason about and cannot silently swallow.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


class NeonAgentError(Exception):
    """Base class for all agent-side errors."""


@dataclass
class ValidationError(NeonAgentError):
    """A pandera or pydantic schema gate failed."""

    schema: str
    failure_cases: list[dict[str, Any]] = field(default_factory=list)
    message: str = ""

    def __str__(self) -> str:
        head = f"[ValidationError] schema={self.schema} message={self.message}"
        if self.failure_cases:
            head += f" failures={len(self.failure_cases)}"
        return head


@dataclass
class QCError(NeonAgentError):
    """A QA/QC filter rejected data the agent was about to analyze."""

    product_id: str
    flag_column: str
    excluded_count: int
    reason: str

    def __str__(self) -> str:
        return (
            f"[QCError] {self.product_id}: {self.excluded_count} records "
            f"excluded on {self.flag_column} — {self.reason}"
        )


@dataclass
class CoverageError(NeonAgentError):
    """Coverage planner found no overlap for the requested combination."""

    products: list[str]
    sites: list[str]
    time_range: tuple[str, str]
    detail: str

    def __str__(self) -> str:
        return (
            f"[CoverageError] no overlap for {self.products} at {self.sites} "
            f"in {self.time_range[0]}..{self.time_range[1]}: {self.detail}"
        )


@dataclass
class ProvenanceError(NeonAgentError):
    """The provenance footer could not be constructed — final answer blocked."""

    missing_fields: list[str]

    def __str__(self) -> str:
        return f"[ProvenanceError] missing required fields: {self.missing_fields}"
