"""AI-powered requirement extraction using Groq."""

import json

from reqbridge.infrastructure.ai.groq_client import GroqAIClient


class RequirementExtractor:
    """Extract structured software requirements from meeting transcripts."""

    def __init__(self):
        self.ai_client = GroqAIClient()

    def extract(self, transcript: str) -> list[dict]:
        """Extract functional and non-functional requirements."""

        if not transcript or not transcript.strip():
            raise ValueError("Meeting transcript cannot be empty.")

        messages = [
            {
                "role": "system",
                "content": """
You are an expert Software Requirements Engineer.

Extract software requirements from meeting transcripts.

Rules:
1. Extract only requirements explicitly stated or clearly implied.
2. Do not invent requirements.
3. Separate individual requirements.
4. Classify each requirement accurately:
   - Functional: describes a system feature, action, or behavior.
   - Non-Functional: describes quality attributes or constraints,
     including performance, security, reliability, usability,
     scalability, and availability.

5. Performance requirements involving response time, processing
   speed, or execution time are Non-Functional.

6. Preserve the original meaning.
7. Support English and Urdu.
8. Write extracted requirements in clear English.
9. If information is insufficient, mention it in the issues field.
Return ONLY valid JSON using this structure:

{
    "requirements": [
        {
            "description": "The system shall...",
            "type": "Functional",
            "source": "Original statement",
            "issues": []
        }
    ]
}

Do not include Markdown or explanations outside JSON.
"""
            },
            {
                "role": "user",
                "content": f"Extract requirements from this meeting transcript:\n\n{transcript}"
            }
        ]

        response = self.ai_client.generate(
            messages=messages,
            temperature=0.1,
            max_tokens=2500,
        )

        try:
            result = json.loads(response)

            requirements = result.get("requirements")

            if not isinstance(requirements, list):
                raise ValueError("Invalid requirements structure.")

            for item in requirements:
                if not isinstance(item, dict):
                    raise ValueError("Invalid requirement entry.")

                if not isinstance(item.get("description"), str):
                    raise ValueError("Requirement description is missing.")

                if item.get("type") not in (
                    "Functional",
                    "Non-Functional",
                ):
                    raise ValueError("Invalid requirement classification.")

            return requirements

        except (json.JSONDecodeError, AttributeError, TypeError) as error:
            raise ValueError(
                "AI returned an invalid requirement extraction response."
            ) from error
