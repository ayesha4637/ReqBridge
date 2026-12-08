
"""Interface for requirement quality analysis."""

from typing import Protocol

from reqbridge.domain.entities.requirement_quality import (
    RequirementQuality,
)


class RequirementAnalyzer(Protocol):
    """Defines the standard requirement analysis operation."""

    def analyze(self, description: str) -> RequirementQuality:
        """Analyze a requirement and return its quality results."""
        ...
