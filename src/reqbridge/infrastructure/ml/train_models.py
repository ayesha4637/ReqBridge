"""Train FR/NFR and ethical requirement classifiers."""

from pathlib import Path

import joblib
import pandas as pd

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    f1_score,
)
from sklearn.model_selection import GroupShuffleSplit
from sklearn.pipeline import Pipeline
from sklearn.svm import LinearSVC


DATA_PATH = Path("data/processed/ethical_promise_cleaned.csv")
MODEL_DIR = Path("models")
MODEL_DIR.mkdir(parents=True, exist_ok=True)


def create_split(df):
    """Split data by project to avoid project overlap."""

    splitter = GroupShuffleSplit(
        n_splits=1,
        test_size=0.20,
        random_state=42,
    )

    train_idx, test_idx = next(
        splitter.split(df, groups=df["ProjectID"])
    )

    return df.iloc[train_idx], df.iloc[test_idx]


def evaluate_models(X_train, X_test, y_train, y_test, task_name):
    """Compare Logistic Regression and Linear SVM."""

    candidates = {
        "logistic_regression": LogisticRegression(
            max_iter=2000,
            class_weight="balanced",
        ),
        "linear_svm": LinearSVC(
            class_weight="balanced",
            random_state=42,
        ),
    }

    results = {}

    for name, classifier in candidates.items():

        pipeline = Pipeline([
            (
                "tfidf",
                TfidfVectorizer(
                    ngram_range=(1, 2),
                    max_features=20000,
                    sublinear_tf=True,
                    strip_accents="unicode",
                ),
            ),
            ("classifier", classifier),
        ])

        pipeline.fit(X_train, y_train)

        predictions = pipeline.predict(X_test)

        accuracy = accuracy_score(y_test, predictions)
        macro_f1 = f1_score(
            y_test,
            predictions,
            average="macro",
            zero_division=0,
        )

        results[name] = {
            "pipeline": pipeline,
            "accuracy": accuracy,
            "macro_f1": macro_f1,
        }

        print(f"\n========== {task_name}: {name} ==========")
        print(f"Accuracy: {accuracy:.4f}")
        print(f"Macro F1: {macro_f1:.4f}")

        print(
            classification_report(
                y_test,
                predictions,
                zero_division=0,
            )
        )

    best_name = max(
        results,
        key=lambda name: results[name]["macro_f1"],
    )

    best = results[best_name]

    model_path = MODEL_DIR / f"{task_name}_classifier.joblib"

    joblib.dump(best["pipeline"], model_path)

    print("\nSelected model:", best_name)
    print("Saved model:", model_path)

    return best


def main():

    df = pd.read_csv(DATA_PATH)

    print("Dataset shape:", df.shape)

    train, test = create_split(df)

    print("Training records:", len(train))
    print("Testing records:", len(test))

    print(
        "Training projects:",
        train["ProjectID"].nunique(),
    )

    print(
        "Testing projects:",
        test["ProjectID"].nunique(),
    )

    # Task 1: Functional / Non-Functional
    print("\n\n######## FR/NFR CLASSIFICATION ########")

    evaluate_models(
        train["text_cleaned"],
        test["text_cleaned"],
        train["requirement_type"],
        test["requirement_type"],
        "fr_nfr",
    )

    # Task 2: Ethical classification
    print("\n\n######## ETHICAL CLASSIFICATION ########")

    evaluate_models(
        train["text_cleaned"],
        test["text_cleaned"],
        train["ethical_label"],
        test["ethical_label"],
        "ethical",
    )


if __name__ == "__main__":
    main()
