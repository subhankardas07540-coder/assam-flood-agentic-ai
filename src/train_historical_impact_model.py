
import json
from pathlib import Path

import joblib
import pandas as pd

from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    classification_report,
    confusion_matrix,
    f1_score,
)
from sklearn.model_selection import LeaveOneOut, cross_val_predict
from sklearn.pipeline import Pipeline
from sklearn.tree import DecisionTreeClassifier


# --------------------------------------------------
# PROJECT PATHS
# --------------------------------------------------

DATA_PATH = Path(
    "data/processed/historical_flood_events_2015_2025_cleaned.csv"
)

MODEL_PATH = Path("models/historical_impact_classifier.joblib")
REPORT_PATH = Path("reports/historical_impact_model_evaluation.json")


def main():

    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)

    # --------------------------------------------------
    # TARGET: HISTORICAL RECORDED IMPACT CATEGORY
    # --------------------------------------------------

    df["villages_affected"] = pd.to_numeric(
        df["villages_affected"], errors="coerce"
    )

    df["impact_category"] = pd.cut(
        df["villages_affected"],
        bins=[-float("inf"), 657.5, 3736.5, float("inf")],
        labels=[
            "Low recorded impact",
            "Moderate recorded impact",
            "High recorded impact",
        ],
        include_lowest=True,
    )

    # --------------------------------------------------
    # FEATURES
    # These are historical event characteristics.
    # They are NOT pre-flood warning indicators.
    # --------------------------------------------------

    feature_columns = [
        "year",
        "districts_affected",
        "deaths",
    ]

    for column in feature_columns:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df = df.dropna(
        subset=["villages_affected", "impact_category"]
    ).copy()

    X = df[feature_columns]
    y = df["impact_category"].astype(str)

    if len(df) < 10 or y.nunique() < 2:
        raise ValueError("Not enough usable data or target classes.")

    # --------------------------------------------------
    # MODEL
    # --------------------------------------------------

    model = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        (
            "classifier",
            DecisionTreeClassifier(
                max_depth=2,
                min_samples_leaf=3,
                random_state=42,
            ),
        ),
    ])

    baseline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("classifier", DummyClassifier(strategy="most_frequent")),
    ])

    # --------------------------------------------------
    # LEAVE-ONE-OUT CROSS-VALIDATION
    # Each event is tested once while the others train.
    # --------------------------------------------------

    cv = LeaveOneOut()

    model_predictions = cross_val_predict(model, X, y, cv=cv)
    baseline_predictions = cross_val_predict(baseline, X, y, cv=cv)

    model_accuracy = accuracy_score(y, model_predictions)
    baseline_accuracy = accuracy_score(y, baseline_predictions)

    model_balanced_accuracy = balanced_accuracy_score(
        y, model_predictions
    )

    model_macro_f1 = f1_score(
        y, model_predictions, average="macro", zero_division=0
    )

    # --------------------------------------------------
    # FINAL FIT ON ALL AVAILABLE HISTORICAL EVENTS
    # --------------------------------------------------

    model.fit(X, y)

    MODEL_PATH.parent.mkdir(parents=True, exist_ok=True)
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)

    joblib.dump(model, MODEL_PATH)

    report = {
        "model": "Decision Tree Classifier",
        "purpose": "Retrospective historical impact classification",
        "records": int(len(df)),
        "features": feature_columns,
        "target": "impact_category",
        "target_thresholds": {
            "low": "villages_affected <= 657.5",
            "moderate": "657.5 < villages_affected <= 3736.5",
            "high": "villages_affected > 3736.5",
        },
        "cross_validation": "Leave-One-Out",
        "decision_tree_accuracy": float(model_accuracy),
        "majority_baseline_accuracy": float(baseline_accuracy),
        "decision_tree_balanced_accuracy": float(
            model_balanced_accuracy
        ),
        "decision_tree_macro_f1": float(model_macro_f1),
        "class_counts": {
            str(key): int(value)
            for key, value in y.value_counts().items()
        },
        "classification_report": classification_report(
            y,
            model_predictions,
            output_dict=True,
            zero_division=0,
        ),
        "confusion_matrix": confusion_matrix(
            y,
            model_predictions,
            labels=[
                "Low recorded impact",
                "Moderate recorded impact",
                "High recorded impact",
            ],
        ).tolist(),
        "warning": (
            "Experimental retrospective classification only. "
            "Features include post-event information. "
            "This is not a future flood prediction or early-warning model."
        ),
    }

    with open(REPORT_PATH, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    # --------------------------------------------------
    # RESULTS
    # --------------------------------------------------

    print("\nHISTORICAL FLOOD IMPACT MODEL")
    print("=" * 50)

    print("Records:", len(df))
    print("\nClass distribution:")
    print(y.value_counts().to_string())

    print("\nLeave-One-Out evaluation:")
    print(f"Decision Tree accuracy: {model_accuracy:.3f}")
    print(f"Majority baseline accuracy: {baseline_accuracy:.3f}")
    print(f"Balanced accuracy: {model_balanced_accuracy:.3f}")
    print(f"Macro F1-score: {model_macro_f1:.3f}")

    print("\nClassification report:")
    print(
        classification_report(
            y, model_predictions, zero_division=0
        )
    )

    print("\nConfusion matrix:")
    print(confusion_matrix(y, model_predictions))

    print("\nSaved model:", MODEL_PATH)
    print("Saved evaluation:", REPORT_PATH)

    print("\nIMPORTANT:")
    print("This is a retrospective experiment, not a flood forecast.")


if __name__ == "__main__":
    main()
