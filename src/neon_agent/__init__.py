"""neon_agent — shared Python library backing the NEON agent skills.

Skill scripts import from this package so that skills stay thin and the
heavy logic lives in one auditable place.
"""

from neon_agent.errors import (
    CoverageError,
    NeonAgentError,
    ProvenanceError,
    QCError,
    ValidationError,
)

__all__ = [
    "NeonAgentError",
    "ValidationError",
    "QCError",
    "CoverageError",
    "ProvenanceError",
]

__version__ = "0.1.0"
