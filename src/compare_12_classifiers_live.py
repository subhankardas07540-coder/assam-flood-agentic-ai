
from pathlib import Path
import json
import warnings

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

from sklearn.base import clone
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler, label_binarize
from sklearn.model_selection import LeaveOneOut
from sklearn.metrics import (
    accuracy_score,
    balanced_accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report,
    roc_curve,
    auc,
    roc_auc_score
)

from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import (
    RandomForestClassifier,
    ExtraTreesClassifier,
    GradientBoostingClassifier
)
from sklearn.svm import SVC
from sklearn.neighbors import KNeighborsClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.naive_bayes import GaussianNB
from sklearn.discriminant_analysis import LinearDiscriminantAnalysis, QuadraticDiscriminantAnalysis
from sklearn.neural_network import MLPClassifier


# ---------------------------------------------------------
# 1. PROJECT PATHS AND SETTINGS
# ---------------------------------------------------------

ROOT = Path(__file__).resolve().parents[1]

DATA_PATH = ROOT / "data" / "processed" / "historical_flood_events_2015_2025_cleaned.csv"
REPORT_DIR = ROOT / "reports" / "live_12_classifier_results"
REPORT_DIR.mkdir(parents=True, exist_ok=True)

FEATURES = ["year", "districts_affected", "deaths"]
TARGET_COLUMN = "villages_affected"

CLASS_NAMES = ["Low", "Moderate", "High"]
RANDOM_STATE = 42

warnings.filterwarnings("ignore")


# ---------------------------------------------------------
# 2. LOAD AND PREPARE DATA
# ---------------------------------------------------------

print("\n" + "=" * 65)
print("ASSAM FLOOD MANAGEMENT - 12 CLASSIFIER LIVE EVALUATION")
print("=" * 65)

if not DATA_PATH.exists():
    raise FileNotFoundError(f"Dataset not found: {DATA_PATH}")

df = pd.read_csv(DATA_PATH)

required_columns = FEATURES + [TARGET_COLUMN]
missing_columns = [c for c in required_columns if c not in df.columns]

if missing_columns:
    raise ValueError(f"Missing dataset columns: {missing_columns}")

df = df[required_columns].copy()

for column in required_columns:
    df[column] = pd.to_numeric(df[column], errors="coerce")

df = df.dropna(subset=[TARGET_COLUMN]).reset_index(drop=True)

# The same impact thresholds used in the earlier comparison.
# These labels describe recorded historical impact.
df["impact_category"] = pd.cut(
    df[TARGET_COLUMN],
    bins=[-np.inf, 657.5, 3736.5, np.inf],
    labels=CLASS_NAMES,
    include_lowest=True
)

df = df.dropna(subset=["impact_category"]).reset_index(drop=True)

X = df[FEATURES]
y = df["impact_category"].astype(str)

if y.nunique() != 3:
    raise ValueError(
        f"Expected 3 impact classes, but found: {sorted(y.unique())}"
    )

print(f"\nDataset loaded: {DATA_PATH.name}")
print(f"Total records: {len(df)}")
print("\nClass distribution:")
print(y.value_counts().reindex(CLASS_NAMES, fill_value=0))


# ---------------------------------------------------------
# 3. DEFINE THE 12 CLASSIFIERS
# ---------------------------------------------------------

classifiers = {
    "Decision Tree": DecisionTreeClassifier(
        random_state=RANDOM_STATE
    ),

    "Random Forest": RandomForestClassifier(
        n_estimators=200,
        random_state=RANDOM_STATE
    ),

    "Extra Trees": ExtraTreesClassifier(
        n_estimators=200,
        random_state=RANDOM_STATE
    ),

    "Gradient Boosting": GradientBoostingClassifier(
        random_state=RANDOM_STATE
    ),

    "Linear SVM": SVC(
        kernel="linear",
        probability=True,
        random_state=RANDOM_STATE
    ),

    "RBF SVM": SVC(
        kernel="rbf",
        probability=True,
        random_state=RANDOM_STATE
    ),

    "KNN": KNeighborsClassifier(
        n_neighbors=5
    ),

    "Logistic Regression": LogisticRegression(
        max_iter=3000,
        random_state=RANDOM_STATE
    ),

    "Gaussian Naive Bayes": GaussianNB(),

    "LDA": LinearDiscriminantAnalysis(),

    "QDA": QuadraticDiscriminantAnalysis(),

    "MLP Neural Network": MLPClassifier(
        hidden_layer_sizes=(50, 25),
        max_iter=2000,
        random_state=RANDOM_STATE
    )
}


# ---------------------------------------------------------
# 4. EVALUATION FUNCTION
# ---------------------------------------------------------

loo = LeaveOneOut()

all_results = []
all_predictions = {}
all_probabilities = {}

print("\nStarting Leave-One-Out Cross-Validation...")
print("Each record is tested once while the other records train the model.\n")

for model_number, (model_name, classifier) in enumerate(
    classifiers.items(), start=1
):

    print("-" * 65)
    print(f"[{model_number}/12] Running: {model_name}")

    pipeline = Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler", StandardScaler()),
        ("classifier", classifier)
    ])

    predictions = []
    probabilities = []

    for train_index, test_index in loo.split(X):
        X_train = X.iloc[train_index]
        X_test = X.iloc[test_index]

        y_train = y.iloc[train_index]

        model = clone(pipeline)
        model.fit(X_train, y_train)

        prediction = model.predict(X_test)[0]
        predictions.append(prediction)

        # Convert probability columns into a consistent class order.
        raw_probability = model.predict_proba(X_test)[0]
        model_classes = model.named_steps["classifier"].classes_

        probability_row = np.zeros(len(CLASS_NAMES))

        for class_index, class_name in enumerate(model_classes):
            destination_index = CLASS_NAMES.index(str(class_name))
            probability_row[destination_index] = raw_probability[class_index]

        probabilities.append(probability_row)

    predictions = np.array(predictions)
    probabilities = np.array(probabilities)

    all_predictions[model_name] = predictions
    all_probabilities[model_name] = probabilities

    accuracy = accuracy_score(y, predictions)
    balanced_accuracy = balanced_accuracy_score(y, predictions)
    precision = precision_score(
        y, predictions, average="macro", zero_division=0
    )
    recall = recall_score(
        y, predictions, average="macro", zero_division=0
    )
    f1 = f1_score(
        y, predictions, average="macro", zero_division=0
    )

    y_binary = label_binarize(y, classes=CLASS_NAMES)

    try:
        roc_auc = roc_auc_score(
            y_binary,
            probabilities,
            average="macro",
            multi_class="ovr"
        )
    except ValueError:
        roc_auc = np.nan

    all_results.append({
        "Model": model_name,
        "Accuracy": accuracy,
        "Balanced Accuracy": balanced_accuracy,
        "Macro Precision": precision,
        "Macro Recall": recall,
        "Macro F1": f1,
        "Macro ROC AUC": roc_auc
    })

    print(f"Accuracy:          {accuracy:.4f} ({accuracy * 100:.2f}%)")
    print(f"Balanced Accuracy: {balanced_accuracy:.4f}")
    print(f"Macro Precision:   {precision:.4f}")
    print(f"Macro Recall:      {recall:.4f}")
    print(f"Macro F1-score:    {f1:.4f}")
    print(f"Macro ROC AUC:     {roc_auc:.4f}")


# ---------------------------------------------------------
# 5. SAVE COMPARISON TABLE
# ---------------------------------------------------------

results_df = pd.DataFrame(all_results)
results_df = results_df.sort_values(
    by="Macro F1", ascending=False
).reset_index(drop=True)

csv_path = REPORT_DIR / "classifier_comparison_12_live.csv"
json_path = REPORT_DIR / "classifier_comparison_12_live.json"

results_df.to_csv(csv_path, index=False)

with open(json_path, "w", encoding="utf-8") as file:
    json.dump(
        results_df.replace({np.nan: None}).to_dict(orient="records"),
        file,
        indent=4
    )

print("\n" + "=" * 65)
print("FINAL 12-CLASSIFIER COMPARISON")
print("=" * 65)
print(results_df.to_string(index=False, float_format=lambda v: f"{v:.4f}"))

print("\nSaved comparison files:")
print(csv_path)
print(json_path)


# ---------------------------------------------------------
# 6. CONFUSION MATRIX FOR EACH CLASSIFIER
# ---------------------------------------------------------

print("\nGenerating 12 confusion matrices...")

for model_name, predictions in all_predictions.items():

    cm = confusion_matrix(
        y,
        predictions,
        labels=CLASS_NAMES
    )

    fig, ax = plt.subplots(figsize=(7, 6))

    image = ax.imshow(cm, interpolation="nearest")
    ax.figure.colorbar(image, ax=ax)

    ax.set(
        xticks=np.arange(len(CLASS_NAMES)),
        yticks=np.arange(len(CLASS_NAMES)),
        xticklabels=CLASS_NAMES,
        yticklabels=CLASS_NAMES,
        xlabel="Predicted Class",
        ylabel="Actual Class",
        title=f"Confusion Matrix - {model_name}"
    )

    plt.setp(
        ax.get_xticklabels(),
        rotation=30,
        ha="right",
        rotation_mode="anchor"
    )

    threshold = cm.max() / 2 if cm.max() else 0

    for row in range(cm.shape[0]):
        for column in range(cm.shape[1]):
            ax.text(
                column,
                row,
                str(cm[row, column]),
                ha="center",
                va="center",
                color="white" if cm[row, column] > threshold else "black"
            )

    fig.tight_layout()

    safe_name = (
        model_name.lower()
        .replace(" ", "_")
        .replace("-", "_")
    )

    output_path = REPORT_DIR / f"confusion_matrix_{safe_name}.png"

    fig.savefig(
        output_path,
        dpi=600,
        bbox_inches="tight"
    )
    plt.close(fig)

    print(f"Saved: {output_path.name}")


# ---------------------------------------------------------
# 7. MULTICLASS ROC CURVE FOR EACH CLASSIFIER
# ---------------------------------------------------------

print("\nGenerating 12 multiclass ROC curves...")

y_binary = label_binarize(y, classes=CLASS_NAMES)

for model_name, probabilities in all_probabilities.items():

    fig, ax = plt.subplots(figsize=(8, 6))

    for class_index, class_name in enumerate(CLASS_NAMES):

        false_positive_rate, true_positive_rate, _ = roc_curve(
            y_binary[:, class_index],
            probabilities[:, class_index]
        )

        class_auc = auc(
            false_positive_rate,
            true_positive_rate
        )

        ax.plot(
            false_positive_rate,
            true_positive_rate,
            label=f"{class_name} (AUC = {class_auc:.3f})"
        )

    ax.plot(
        [0, 1],
        [0, 1],
        linestyle="--",
        label="Random Classifier"
    )

    ax.set(
        xlabel="False Positive Rate",
        ylabel="True Positive Rate",
        title=f"One-vs-Rest ROC Curve - {model_name}",
        xlim=(0, 1),
        ylim=(0, 1.05)
    )

    ax.legend(loc="lower right")
    ax.grid(True, alpha=0.3)

    fig.tight_layout()

    safe_name = (
        model_name.lower()
        .replace(" ", "_")
        .replace("-", "_")
    )

    output_path = REPORT_DIR / f"roc_curve_{safe_name}.png"

    fig.savefig(
        output_path,
        dpi=600,
        bbox_inches="tight"
    )
    plt.close(fig)

    print(f"Saved: {output_path.name}")


# ---------------------------------------------------------
# 8. CLASSIFICATION REPORTS
# ---------------------------------------------------------

print("\nSaving detailed classification reports...")

for model_name, predictions in all_predictions.items():

    report = classification_report(
        y,
        predictions,
        labels=CLASS_NAMES,
        zero_division=0
    )

    safe_name = (
        model_name.lower()
        .replace(" ", "_")
        .replace("-", "_")
    )

    report_path = REPORT_DIR / f"classification_report_{safe_name}.txt"
    report_path.write_text(report, encoding="utf-8")


# ---------------------------------------------------------
# 9. FINAL SUMMARY
# ---------------------------------------------------------

best_model = results_df.iloc[0]

print("\n" + "=" * 65)
print("EVALUATION COMPLETED SUCCESSFULLY")
print("=" * 65)

print(f"Total records evaluated: {len(df)}")
print(f"Classifiers evaluated: {len(classifiers)}")
print("Validation method: Leave-One-Out Cross-Validation")

print("\nHighest Macro F1 result:")
print(f"Model: {best_model['Model']}")
print(f"Macro F1: {best_model['Macro F1']:.4f}")
print(f"Accuracy: {best_model['Accuracy']:.4f}")

print(f"\nAll output files are saved in:\n{REPORT_DIR}")
print("\nNo original model or evaluation report was overwritten.")
