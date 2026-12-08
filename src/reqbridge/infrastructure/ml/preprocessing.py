"""Prepare the PROMISE ethical requirements dataset."""

from pathlib import Path

import pandas as pd


RAW_PATH = Path("data/raw/ethical_promise_nfr.csv")
OUTPUT_PATH = Path("data/processed/ethical_promise_cleaned.csv")


def clean_dataset():

    df = pd.read_csv(RAW_PATH)

    print("Original dataset:", df.shape)

    # Remove completely duplicated rows.
    df = df.drop_duplicates()

    # Normalize requirement text.
    df["RequirementText"] = (
        df["RequirementText"]
        .astype(str)
        .str.strip()
    )

    # Normalize classification labels.
    for column in ["functional_label", "ethical_label"]:
        df[column] = df[column].astype(str).str.strip()

    # Remove empty records.
    df = df[
        df["RequirementText"].ne("")
        & df["functional_label"].ne("")
        & df["ethical_label"].ne("")
    ]

    # Binary FR/NFR target.
    df["requirement_type"] = df["functional_label"].apply(
        lambda label: (
            "Functional"
            if label.lower() == "functional"
            else "Non-Functional"
        )
    )

    # Normalize requirement text for ML.
    df["text_cleaned"] = (
        df["RequirementText"]
        .str.lower()
        .str.replace(r"[^a-z0-9\s]", " ", regex=True)
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )

    # Remove duplicate records using project and requirement text.
    df = df.drop_duplicates(
        subset=["ProjectID", "text_cleaned"]
    )

    OUTPUT_PATH.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    df.to_csv(OUTPUT_PATH, index=False)

    print("\nCleaned dataset:", df.shape)
    print("\nFR/NFR distribution:")
    print(df["requirement_type"].value_counts())

    print("\nEthical distribution:")
    print(df["ethical_label"].value_counts())

    print("\nSaved to:", OUTPUT_PATH)


if __name__ == "__main__":
    clean_dataset()
