
"""Service for generating and managing requirement clarifications."""

from datetime import datetime, timezone
from uuid import uuid4

from reqbridge.domain.entities.requirement_quality import (
    RequirementQualityChecker,
)
from reqbridge.infrastructure.database.clarification_repository import (
    ClarificationRepository,
)
from reqbridge.infrastructure.database.requirement_repository import (
    RequirementRepository,
)


class ClarificationService:
    """Generates clarification questions and manages client answers."""

    def __init__(self):
        self.clarification_repository = ClarificationRepository()
        self.requirement_repository = RequirementRepository()
        self.quality_checker = RequirementQualityChecker()

    def generate_questions(self, requirement_id: str) -> list[dict] | None:
        """Generate clarification questions based on requirement quality."""

        requirement = self.requirement_repository.get_by_id(requirement_id)

        if requirement is None:
            return None

        existing_descriptions = (
            self.requirement_repository.get_descriptions_except(requirement_id)
        )

        quality = self.quality_checker.analyze(
            description=requirement["description"],
            existing_requirements=existing_descriptions,
        )

        questions = []

        if quality.is_vague:
            questions.append(
                "Can you provide more specific details about this requirement?"
            )

        if quality.is_incomplete:
            questions.append(
                "Can you explain the missing details or expected behavior?"
            )

        if quality.is_duplicate:
            questions.append(
                "This requirement may already exist. Can you clarify how it differs?"
            )

        if quality.is_conflicting:
            questions.append(
                "This requirement may conflict with another requirement. "
                "Can you clarify the intended behavior?"
            )

        existing_questions = self.clarification_repository.get_by_requirement(
            requirement_id
        )

        existing_question_texts = {
            item["question"] for item in existing_questions
        }

        created_questions = []

        for question in questions:
            if question in existing_question_texts:
                continue

            clarification = {
                "clarification_id": str(uuid4()),
                "requirement_id": requirement_id,
                "question": question,
                "answer": None,
                "status": "pending",
                "created_at": datetime.now(timezone.utc),
                "answered_at": None,
            }

            self.clarification_repository.save(clarification)
            created_questions.append(clarification)

        return created_questions

    def get_questions(self, requirement_id: str) -> list[dict] | None:
        """Retrieve all clarification questions for a requirement."""

        requirement = self.requirement_repository.get_by_id(requirement_id)

        if requirement is None:
            return None

        return self.clarification_repository.get_by_requirement(requirement_id)

    def get_pending_questions(self, requirement_id: str) -> list[dict] | None:
        """Retrieve unanswered clarification questions."""

        requirement = self.requirement_repository.get_by_id(requirement_id)

        if requirement is None:
            return None

        return self.clarification_repository.get_pending(requirement_id)

    def submit_answer(self, clarification_id: str, answer: str) -> dict | None:
        """Save an answer and re-analyze when all questions are answered."""

        answer = answer.strip()

        if not answer:
            raise ValueError("Answer cannot be empty.")

        clarification = self.clarification_repository.get_by_id(
            clarification_id
        )

        if clarification is None:
            return None

        requirement_id = clarification["requirement_id"]

        saved = self.clarification_repository.submit_answer(
            clarification_id,
            answer,
        )

        if not saved:
            return None

        pending_questions = self.clarification_repository.get_pending(
            requirement_id
        )

        if pending_questions:
            return {
                "message": "Answer saved. Other clarification questions are still pending.",
                "clarification_completed": False,
                "pending_questions": len(pending_questions),
            }

        requirement = self.requirement_repository.get_by_id(requirement_id)

        if requirement is None:
            return None

        all_clarifications = (
            self.clarification_repository.get_by_requirement(requirement_id)
        )

        answered_clarifications = [
            item for item in all_clarifications if item["answer"]
        ]

        clarification_details = "\n".join(
            f"Question: {item['question']}\nAnswer: {item['answer']}"
            for item in answered_clarifications
        )

        clarified_description = (
            f"Original requirement:\n{requirement['description']}\n\n"
            f"Client clarifications:\n{clarification_details}"
        )

        existing_descriptions = (
            self.requirement_repository.get_descriptions_except(requirement_id)
        )

        quality = self.quality_checker.analyze(
            description=clarified_description,
            existing_requirements=existing_descriptions,
        )

        self.requirement_repository.save_clarification_result(
            requirement_id=requirement_id,
            clarified_description=clarified_description,
            quality=quality,
        )

        return {
            "message": "All answers saved. Clarified requirement was analyzed successfully.",
            "clarification_completed": True,
            "clarified_description": clarified_description,
            "quality_analysis": {
                "is_vague": quality.is_vague,
                "is_incomplete": quality.is_incomplete,
                "is_duplicate": quality.is_duplicate,
                "is_conflicting": quality.is_conflicting,
                "issues": quality.issues,
            },
        }
