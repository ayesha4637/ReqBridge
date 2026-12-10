"""Application service for ReqBridge requirement analysis."""

from reqbridge.domain.entities.requirement import Requirement
from reqbridge.domain.entities.requirement_quality import (
    RequirementQuality,
    RequirementQualityChecker,
)
from reqbridge.infrastructure.database.requirement_repository import (
    RequirementRepository,
)
from reqbridge.infrastructure.ml.requirement_classifier import (
    RequirementClassifier,
)


class RequirementAnalysisService:
    """Combines rule-based and ML-based requirement analysis."""

    def __init__(self):
        self.quality_checker = RequirementQualityChecker()
        self.requirement_classifier = RequirementClassifier()
        self.requirement_repository = RequirementRepository()

    def _analyze(
        self,
        description: str,
        existing_requirements: list[str] | None = None,
    ) -> RequirementQuality:
        """Perform quality checking and ML classification."""

        quality = self.quality_checker.analyze(
            description=description,
            existing_requirements=existing_requirements,
        )

        predictions = self.requirement_classifier.classify(description)

        quality.requirement_type = predictions["requirement_type"]
        quality.ethical_category = predictions["ethical_category"]

        return quality

    def analyze_requirement(
        self,
        requirement: Requirement,
        existing_requirements: list[Requirement] | None = None,
    ) -> RequirementQuality:
        """Analyze a requirement without saving it."""

        existing_descriptions = [
            item.description for item in (existing_requirements or [])
        ]

        return self._analyze(
            requirement.description,
            existing_descriptions,
        )

    def submit_requirement(
        self,
        requirement: Requirement,
        project_id: str | None = None,
        meeting_id: str | None = None,
    ) -> RequirementQuality:
        """Analyze and save a requirement with optional associations."""

        existing_descriptions = [
            item["description"]
            for item in self.requirement_repository.get_all(
                project_id=project_id
            )
        ]

        quality = self._analyze(
            requirement.description,
            existing_descriptions,
        )

        self.requirement_repository.save(
            requirement=requirement,
            quality=quality,
            project_id=project_id,
            meeting_id=meeting_id,
        )

        return quality

    def edit_requirement(
        self,
        requirement_id: str,
        description: str,
        language: str,
    ) -> RequirementQuality | None:
        """Edit and reanalyze an existing requirement."""

        existing = self.requirement_repository.get_by_id(requirement_id)

        if existing is None:
            return None

        updated_requirement = Requirement(
            description=description,
            language=language,
        )

        existing_descriptions = (
            self.requirement_repository.get_descriptions_except(
                requirement_id
            )
        )

        quality = self._analyze(
            updated_requirement.description,
            existing_descriptions,
        )

        self.requirement_repository.update_requirement(
            requirement_id=requirement_id,
            description=updated_requirement.description,
            language=updated_requirement.language,
            quality=quality,
        )

        return quality
