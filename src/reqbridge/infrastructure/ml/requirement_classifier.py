"""Load trained PROMISE-based models and classify requirements."""

from pathlib import Path

import joblib


class RequirementClassifier:
    """Predict requirement type and ethical category using trained ML models."""

    def __init__(self):
        project_root = Path(__file__).resolve().parents[4]
        models_dir = project_root / "models"

        fr_nfr_path = models_dir / "fr_nfr_classifier.joblib"
        ethical_path = models_dir / "ethical_classifier.joblib"

        if not fr_nfr_path.exists():
            raise FileNotFoundError(
                f"FR/NFR model not found: {fr_nfr_path}"
            )

        if not ethical_path.exists():
            raise FileNotFoundError(
                f"Ethical model not found: {ethical_path}"
            )

        self.fr_nfr_model = joblib.load(fr_nfr_path)
        self.ethical_model = joblib.load(ethical_path)

    def classify(self, description: str) -> dict[str, str]:
        """Predict the requirement type and ethical category."""

        if not description or not description.strip():
            raise ValueError("Requirement description cannot be empty.")

        text = [description.strip()]

        requirement_type = self.fr_nfr_model.predict(text)[0]
        ethical_category = self.ethical_model.predict(text)[0]

        return {
            "requirement_type": str(requirement_type),
            "ethical_category": str(ethical_category),
        }
