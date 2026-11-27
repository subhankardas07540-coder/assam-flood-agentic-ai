
import json
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

from sklearn.dummy import DummyClassifier
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import LeaveOneOut, cross_val_predict
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
)

from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import (
    RandomForestClassifier,
    ExtraTreesClassifier,
    GradientBoostingClassifier,
)
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.discriminant_analysis import (
    LinearDiscriminantAnalysis,
    QuadraticDiscriminantAnalysis,
)
from sklearn.neural_network import MLPClassifier


ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = ROOT / "data/processed/historical_flood_events_2015_2025_cleaned.csv"
OUTPUT_PATH = ROOT / "reports/classifier_comparison_12.csv"
JSON_PATH = ROOT / "reports/classifier_comparison_12.json"

FEATURES = ["year", "districts_affected", "deaths"]

LABELS = [
    "Low recorded impact",
    "Moderate recorded impact",
    "High recorded impact",
]


def load_dataset():
    if not DATA_PATH.exists():
        raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

    df = pd.read_csv(DATA_PATH)

    df["villages_affected"] = pd.to_numeric(
        df["villages_affected"], errors="coerce"
    )

    df["impact_category"] = pd.cut(
        df["villages_affected"],
        bins=[-np.inf, 657.5, 3736.5, np.inf],
        labels=LABELS,
        include_lowest=True,
    )

    for column in FEATURES:
        df[column] = pd.to_numeric(df[column], errors="coerce")

    df = df.dropna(
        subset=["villages_affected", "impact_category"]
    ).copy()

    X = df[FEATURES]
    y = df["impact_category"].astype(str)

    if len(df) != 36:
        raise ValueError(
            f"Expected 36 records to match original evaluation, "
            f"but found {len(df)}. Check the dataset before proceeding."
        )

    if y.nunique() != 3:
        raise ValueError("Expected all three impact categories.")

    return X, y


def build_pipeline(classifier, scale=False):
    steps = [
        ("imputer", SimpleImputer(strategy="median"))
    ]

    if scale:
        steps.append(("scaler", StandardScaler()))

    steps.append(("classifier", classifier))

    return Pipeline(steps)


def build_models():
    return {
        "Decision Tree": build_pipeline(
            DecisionTreeClassifier(
                max_depth=2,
                min_samples_leaf=3,
                random_state=42,
            )
        ),

        "Random Forest": build_pipeline(
            RandomForestClassifier(
                n_estimators=200,
                random_state=42,
            )
        ),

        "Extra Trees": build_pipeline(
            ExtraTreesClassifier(
                n_estimators=200,
                random_state=42,
            )
        ),

        "Gradient Boosting": build_pipeline(
            GradientBoostingClassifier(random_state=42)
        ),

        "Linear SVM": build_pipeline(
            SVC(kernel="linear"),
            scale=True,
        ),

        "RBF SVM": build_pipeline(
            SVC(kernel="rbf"),
            scale=True,
        ),

        "KNN": build_pipeline(
            KNeighborsClassifier(n_neighbors=3),
            scale=True,
        ),

        "Logistic Regression": build_pipeline(
            LogisticRegression(max_iter=2000, random_state=42),
            scale=True,
        ),

        "Gaussian Naive Bayes": build_pipeline(
            GaussianNB()
        ),

        "LDA": build_pipeline(
            LinearDiscriminantAnalysis(),
            scale=True,
        ),

        "QDA": build_pipeline(
            QuadraticDiscriminantAnalysis(),
            scale=True,
        ),

        "MLP Neural Network": build_pipeline(
            MLPClassifier(
                hidden_layer_sizes=(20,),
                max_iter=2000,
                random_state=42,
            ),
            scale=True,
        ),

        "Majority Baseline": build_pipeline(
            DummyClassifier(strategy="most_frequent")
        ),
    }


def main():
    X, y = load_dataset()
    cv = LeaveOneOut()

    print("Dataset records:", len(X))
    print("\nClass distribution:")
    print(y.value_counts().to_string())

    results = []

    for name, model in build_models().items():
        print(f"\nEvaluating: {name}")

        with warnings.catch_warnings():
            warnings.simplefilter("ignore")

            predictions = cross_val_predict(
                model,
                X,
                y,
                cv=cv,
                method="predict",
            )

        results.append({
            "Model": name,
            "Accuracy": accuracy_score(y, predictions),
            "Balanced Accuracy": balanced_accuracy_score(
                y, predictions
            ),
            "Macro Precision": precision_score(
                y, predictions,
                labels=LABELS,
                average="macro",
                zero_division=0,
            ),
            "Macro Recall": recall_score(
                y, predictions,
                labels=LABELS,
                average="macro",
                zero_division=0,
            ),
            "Macro F1": f1_score(
                y, predictions,
                labels=LABELS,
                average="macro",
                zero_division=0,
            ),
        })

    result_df = pd.DataFrame(results)

    result_df = result_df.sort_values(
        "Accuracy", ascending=False
    ).reset_index(drop=True)

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

    result_df.to_csv(OUTPUT_PATH, index=False)

    report = {
        "dataset": str(DATA_PATH),
        "records": len(X),
        "features": FEATURES,
        "target": "impact_category",
        "target_thresholds": {
            "low": "villages_affected <= 657.5",
            "moderate": "657.5 < villages_affected <= 3736.5",
            "high": "villages_affected > 3736.5",
        },
        "cross_validation": "Leave-One-Out",
        "class_counts": {
            str(k): int(v) for k, v in y.value_counts().items()
        },
        "results": result_df.to_dict(orient="records"),
        "warning": (
            "Retrospective historical impact classification only. "
            "Features include post-event information. "
            "This is not a future flood prediction model."
        ),
    }

    with open(JSON_PATH, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n" + "=" * 65)
    print("COMPARISON OF 12 CLASSIFIERS")
    print("=" * 65)
    print(result_df.to_string(index=False))

    print("\nSaved CSV:", OUTPUT_PATH)
    print("Saved JSON:", JSON_PATH)


if __name__ == "__main__":
    main()
