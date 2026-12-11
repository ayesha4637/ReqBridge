
"""AI-powered requirement clarification service."""

import json
import re
from dataclasses import asdict, is_dataclass
from datetime import UTC, datetime
from uuid import uuid4

from reqbridge.core.logger import get_logger
from reqbridge.domain.entities.requirement_quality import (
    RequirementQualityChecker,
)
from reqbridge.infrastructure.ai.groq_client import GroqAIClient
from reqbridge.infrastructure.database.clarification_repository import (
    ClarificationRepository,
)
from reqbridge.infrastructure.database.requirement_repository import (
    RequirementRepository,
)

logger = get_logger(__name__)


class ClarificationService:
    """Generates and manages requirement clarification questions."""

    MAX_QUESTIONS = 5

    def __init__(self):
        self.quality_checker = RequirementQualityChecker()
        self.clarification_repository = ClarificationRepository()
        self.requirement_repository = RequirementRepository()

    @staticmethod
    def _get_value(data, key, default=None):
        """Read a value from either a dictionary or an object."""
        if isinstance(data, dict):
            return data.get(key, default)

        return getattr(data, key, default)

    @staticmethod
    def _serialize_quality(quality_analysis) -> dict:
        """Convert quality analysis into a JSON-compatible dictionary."""
        if is_dataclass(quality_analysis):
            return asdict(quality_analysis)

        if isinstance(quality_analysis, dict):
            return quality_analysis

        return {}

    @staticmethod
    def _parse_questions(response: str) -> list[str]:
        """Extract a clean list of questions from an AI response."""

        if not isinstance(response, str) or not response.strip():
            return []

        cleaned = response.strip()

        cleaned = re.sub(
            r"^```(?:json)?\s*|\s*```$",
            "",
            cleaned,
            flags=re.IGNORECASE,
        ).strip()

        try:
            parsed = json.loads(cleaned)

        except json.JSONDecodeError:
            match = re.search(r"\[[\s\S]*\]", cleaned)

            if not match:
                return []

            try:
                parsed = json.loads(match.group(0))

            except json.JSONDecodeError:
                return []

        if isinstance(parsed, dict):
            parsed = parsed.get("questions", [])

        if not isinstance(parsed, list):
            return []

        questions = []
        seen = set()

        for item in parsed:

            if not isinstance(item, str):
                continue

            question = re.sub(r"\s+", " ", item).strip()

            if len(question) < 8:
                continue

            normalized = question.casefold()

            if normalized in seen:
                continue

            seen.add(normalized)
            questions.append(question)

            if len(questions) >= ClarificationService.MAX_QUESTIONS:
                break

        return questions

    def _get_issue_count(self, quality_analysis) -> int:
        """Determine the question limit from detected quality issues."""

        issue_fields = (
            "is_vague",
            "is_incomplete",
            "is_duplicate",
            "is_conflicting",
        )

        detected_flags = [
            field
            for field in issue_fields
            if self._get_value(quality_analysis, field, False) is True
        ]

        flags = self._get_value(
            quality_analysis,
            "flags",
            self._get_value(quality_analysis, "quality_flags", []),
        )

        issues = self._get_value(
            quality_analysis,
            "issues",
            [],
        )

        if detected_flags:
            count = len(detected_flags)

        elif isinstance(flags, list) and flags:
            count = len(flags)

        elif isinstance(issues, list) and issues:
            count = len(issues)

        elif isinstance(quality_analysis, (dict,)) or is_dataclass(
            quality_analysis
        ):
            return 0

        else:
            # Handles mocked or legacy quality-analysis objects.
            # The AI can still determine the relevant questions.
            return self.MAX_QUESTIONS

        return max(1, min(count, self.MAX_QUESTIONS))

    def _create_fallback_questions(
        self,
        quality_analysis,
        limit: int,
        language: str = "English",
    ) -> list[str]:
        """Create issue-specific questions when AI generation fails."""

        if limit <= 0:
            return []

        flags = self._get_value(
            quality_analysis,
            "flags",
            self._get_value(quality_analysis, "quality_flags", []),
        )

        issues = self._get_value(
            quality_analysis,
            "issues",
            [],
        )

        detected_issues = []

        if isinstance(flags, list):
            detected_issues.extend(flags)

        if isinstance(issues, list):
            detected_issues.extend(issues)

        # Include Boolean quality indicators.
        boolean_issues = {
            "is_vague": "vague",
            "is_incomplete": "incomplete",
            "is_duplicate": "duplicate",
            "is_conflicting": "conflict",
        }

        for field, category in boolean_issues.items():

            if self._get_value(quality_analysis, field, False) is True:
                detected_issues.append(category)

        questions = []
        seen_categories = set()

        is_urdu = str(language).strip().lower() in (
            "urdu",
            "ur",
            "اردو",
        )

        for flag in detected_issues:

            if isinstance(flag, dict):
                issue = str(
                    flag.get("type")
                    or flag.get("category")
                    or flag.get("message")
                    or flag.get("description")
                    or ""
                ).lower()

            else:
                issue = str(flag).lower()

            if any(
                word in issue
                for word in ("vague", "unclear", "ambiguous")
            ):
                category = "vague"

            elif any(
                word in issue
                for word in ("incomplete", "missing", "short", "detail")
            ):
                category = "incomplete"

            elif any(
                word in issue
                for word in ("duplicate", "similar")
            ):
                category = "duplicate"

            elif any(
                word in issue
                for word in ("conflict", "contradict")
            ):
                category = "conflict"

            else:
                category = "general"

            if category in seen_categories:
                continue

            seen_categories.add(category)

            if is_urdu:
                fallback_questions = {
                    "vague": (
                        "کیا آپ اس ضرورت کی مزید وضاحت کر سکتے ہیں "
                        "اور کوئی مثال دے سکتے ہیں؟"
                    ),
                    "incomplete": (
                        "کیا آپ اس ضرورت کو مکمل طور پر سمجھنے کے لیے "
                        "مزید ضروری تفصیلات فراہم کر سکتے ہیں؟"
                    ),
                    "duplicate": (
                        "کیا اس ضرورت کا مقصد پہلے سے موجود ملتی جلتی "
                        "ضرورت سے مختلف ہے؟"
                    ),
                    "conflict": (
                        "ان متضاد ضروریات میں سے کس ضرورت کو ترجیح "
                        "دی جانی چاہیے؟"
                    ),
                    "general": (
                        "کیا آپ اس ضرورت کے متوقع طریقہ کار کی مزید "
                        "وضاحت کر سکتے ہیں؟"
                    ),
                }

            else:
                fallback_questions = {
                    "vague": (
                        "Could you clarify this requirement with more "
                        "specific details or an example?"
                    ),
                    "incomplete": (
                        "Could you provide the missing details needed "
                        "to understand this requirement completely?"
                    ),
                    "duplicate": (
                        "Is this requirement intended to be separate "
                        "from the similar existing requirement?"
                    ),
                    "conflict": (
                        "Which requirement should take priority where "
                        "these requirements conflict?"
                    ),
                    "general": (
                        "Could you explain the expected behavior of "
                        "this requirement in more detail?"
                    ),
                }

            questions.append(fallback_questions[category])

            if len(questions) >= limit:
                break

        return questions[:limit]

    def _generate_ai_questions(
        self,
        description: str,
        language: str,
        quality_analysis,
        existing_questions: list[str],
        answered_context: list[str],
        limit: int,
    ) -> list[str]:
        """Generate contextual clarification questions using Groq."""

        quality_data = self._serialize_quality(quality_analysis)

        prompt = f"""
You are a professional requirements engineering assistant.

Analyze the requirement and generate clarification questions.

Requirement:
{description}

Requirement language:
{language}

Quality analysis:
{json.dumps(quality_data, ensure_ascii=False, indent=2)}

Previously asked questions:
{json.dumps(existing_questions, ensure_ascii=False)}

Previously provided answers:
{json.dumps(answered_context, ensure_ascii=False)}

Instructions:
1. Generate no more than {limit} questions.
2. Ask only questions that resolve genuine ambiguity, missing details,
   incompleteness, duplication, or conflicts.
3. Questions must be specific to the supplied requirement.
4. Do not repeat previously asked questions.
5. Do not ask questions that have already been answered.
6. Preserve the language of the original requirement.
7. If the requirement is in Urdu, write the questions in Urdu.
8. Do not invent features or expand the project scope.
9. Do not ask unnecessary questions about already clear information.
10. Return valid JSON only, using this exact structure:

{{
  "questions": [
    "First clarification question?"
  ]
}}
"""

        client = GroqAIClient()

        response = client.generate(
            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are an expert requirements analyst. "
                        "Return only valid JSON."
                    ),
                },
                {
                    "role": "user",
                    "content": prompt,
                },
            ],
            temperature=0.2,
            max_tokens=1200,
        )

        return self._parse_questions(response)[:limit]

    def generate_questions(self, requirement_id: str):
        """Generate clarification questions for a requirement."""

        requirement = self.requirement_repository.get_by_id(
            requirement_id
        )

        if not requirement:
            return None

        description = self._get_value(
            requirement,
            "description",
            "",
        )

        language = self._get_value(
            requirement,
            "language",
            "English",
        )

        if not isinstance(description, str) or not description.strip():
            return []

        existing_requirements = (
            self.requirement_repository.get_descriptions_except(
                requirement_id
            )
        )

        quality_analysis = self.quality_checker.analyze(
            description=description,
            existing_requirements=existing_requirements,
        )

        limit = self._get_issue_count(quality_analysis)

        if limit == 0:
            return []

        existing_clarifications = (
            self.clarification_repository.get_by_requirement(
                requirement_id
            )
        )

        pending_questions = [
            item
            for item in existing_clarifications
            if item.get("status") == "pending"
        ]

        if pending_questions:
            return []

        existing_question_texts = [
            item.get("question", "")
            for item in existing_clarifications
            if item.get("question")
        ]

        # Support older records where status was not stored.
        answered_context = [
            (
                f"Question: {item.get('question', '')}\n"
                f"Answer: {item.get('answer', '')}"
            )
            for item in existing_clarifications
            if item.get("answer")
            and item.get("status") in (None, "answered")
        ]

        try:
            questions = self._generate_ai_questions(
                description=description,
                language=language,
                quality_analysis=quality_analysis,
                existing_questions=existing_question_texts,
                answered_context=answered_context,
                limit=limit,
            )

        except Exception:
            logger.exception(
                "AI clarification generation failed for requirement %s.",
                requirement_id,
            )

            questions = []

        if not questions:
            questions = self._create_fallback_questions(
                quality_analysis=quality_analysis,
                limit=limit,
                language=language,
            )

        seen = {
            question.strip().casefold()
            for question in existing_question_texts
            if isinstance(question, str) and question.strip()
        }

        unique_questions = []

        for question in questions:

            if not isinstance(question, str):
                continue

            normalized = question.strip().casefold()

            if not normalized or normalized in seen:
                continue

            seen.add(normalized)
            unique_questions.append(question.strip())

            if len(unique_questions) >= limit:
                break

        if not unique_questions:
            return []

        now = datetime.now(UTC)
        saved_questions = []

        for question in unique_questions:

            clarification = {
                "clarification_id": str(uuid4()),
                "requirement_id": str(requirement_id),
                "question": question,
                "answer": None,
                "status": "pending",
                "created_at": now,
                "answered_at": None,
            }

            self.clarification_repository.save(clarification)
            saved_questions.append(clarification)

        return saved_questions

    def get_questions(self, requirement_id: str) -> list[dict] | None:
        """Retrieve all clarification questions for an existing requirement."""

        requirement = self.requirement_repository.get_by_id(
            requirement_id
        )

        if requirement is None:
            return None

        return self.clarification_repository.get_by_requirement(
            requirement_id
        )

    def get_pending_questions(self, requirement_id: str) -> list[dict]:
        """Retrieve unanswered clarification questions."""

        return self.clarification_repository.get_pending(
            requirement_id
        )

    def submit_answer(
        self,
        clarification_id: str,
        answer: str,
    ) -> dict | None:
        """Save an answer and re-evaluate the requirement when complete."""

        if not isinstance(answer, str) or not answer.strip():
            raise ValueError("Answer cannot be empty.")

        clarification = self.clarification_repository.get_by_id(
            clarification_id
        )

        if not clarification:
            return None

        status = clarification.get("status")

        if status is not None and status != "pending":
            return None

        requirement_id = clarification.get("requirement_id")

        if not self.clarification_repository.submit_answer(
            clarification_id,
            answer.strip(),
        ):
            return None

        pending_questions = self.get_pending_questions(requirement_id)

        if pending_questions:
            return {
                "success": True,
                "clarification_completed": False,
                "message": (
                    "Answer saved. More clarification questions remain."
                ),
                "pending_questions": len(pending_questions),
            }

        requirement = self.requirement_repository.get_by_id(
            requirement_id
        )

        if not requirement:
            return None

        original_description = self._get_value(
            requirement,
            "description",
            "",
        )

        all_clarifications = self.get_questions(requirement_id)

        if all_clarifications is None:
            return None

        answered_items = [
            item
            for item in all_clarifications
            if item.get("answer")
            and item.get("status") in (None, "answered")
        ]

        clarification_text = "\n".join(
            (
                f"Question: {item.get('question', '')}\n"
                f"Answer: {item.get('answer', '')}"
            )
            for item in answered_items
        )

        clarified_description = (
            f"{original_description}\n\n"
            f"Clarification details:\n{clarification_text}"
        )

        existing_requirements = (
            self.requirement_repository.get_descriptions_except(
                requirement_id
            )
        )

        quality_analysis = self.quality_checker.analyze(
            description=clarified_description,
            existing_requirements=existing_requirements,
        )

        saved = self.requirement_repository.save_clarification_result(
            requirement_id=requirement_id,
            clarified_description=clarified_description,
            quality=quality_analysis,
        )

        if not saved:
            raise RuntimeError(
                "Failed to save the completed clarification result."
            )

        return {
            "success": True,
            "clarification_completed": True,
            "message": "All clarification answers have been saved.",
            "clarified_description": clarified_description,
            "quality_analysis": quality_analysis,
        }

    def verify_answer(
        self,
        clarification_id: str,
        verified_by: str,
    ) -> bool:
        """Verify an answered clarification by an administrator."""

        if not verified_by or not str(verified_by).strip():
            raise ValueError("Administrator ID cannot be empty.")

        clarification = self.clarification_repository.get_by_id(
            clarification_id
        )

        if not clarification:
            return False

        if clarification.get("status") != "answered":
            return False

        return self.clarification_repository.verify_answer(
            clarification_id,
            str(verified_by),
        )
