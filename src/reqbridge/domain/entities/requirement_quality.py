"""Basic and ML-based requirement quality checks for ReqBridge."""

from dataclasses import dataclass
from difflib import SequenceMatcher
import re


@dataclass
class RequirementQuality:
    """Stores rule-based and ML-based requirement analysis results."""

    is_vague: bool
    is_incomplete: bool
    issues: list[str]
    is_duplicate: bool = False
    is_conflicting: bool = False
    requirement_type: str | None = None
    ethical_category: str | None = None


class RequirementQualityChecker:
    """Identify vague, incomplete, duplicate, and conflicting requirements."""

    VAGUE_WORDS = {
        "fast",
        "easy",
        "user-friendly",
        "quick",
        "efficient",
        "better",
        "good",
        "secure",
    }

    NEGATION_WORDS = {
        "not",
        "cannot",
        "can't",
        "never",
        "mustn't",
        "shouldn't",
    }

    def analyze(
        self,
        description: str,
        existing_requirements: list[str] | None = None,
    ) -> RequirementQuality:
        """Analyze a requirement using rule-based quality checks."""

        issues = []
        text = description.strip().lower()

        if len(text) < 10:
            issues.append("Requirement is too short or incomplete.")

        found_vague_words = [
            word for word in self.VAGUE_WORDS if word in text
        ]

        if found_vague_words:
            issues.append(
                "Requirement contains vague words: "
                + ", ".join(found_vague_words)
            )

        is_duplicate = False
        is_conflicting = False

        for existing in existing_requirements or []:
            existing_text = existing.strip().lower()

            if not existing_text:
                continue

            current_normalized = self._normalize(text)
            existing_normalized = self._normalize(existing_text)

            similarity = SequenceMatcher(
                None,
                current_normalized,
                existing_normalized,
            ).ratio()

            current_negation = self._has_negation(text)
            existing_negation = self._has_negation(existing_text)

            if similarity >= 0.85 and current_negation != existing_negation:
                is_conflicting = True
                issues.append(
                    "Requirement may conflict with an existing requirement."
                )
                break

            if similarity >= 0.85:
                is_duplicate = True
                issues.append(
                    "Requirement may duplicate an existing requirement."
                )
                break

        return RequirementQuality(
            is_vague=bool(found_vague_words),
            is_incomplete=len(text) < 10,
            issues=issues,
            is_duplicate=is_duplicate,
            is_conflicting=is_conflicting,
        )

    def _normalize(self, text: str) -> str:
        """Normalize text before comparing requirements."""

        words = re.findall(r"\b\w+\b", text)
        return " ".join(words)

    def _has_negation(self, text: str) -> bool:
        """Check whether a requirement contains a negation word."""

        words = set(re.findall(r"\b[\w']+\b", text))
        return bool(words.intersection(self.NEGATION_WORDS))
