
import os
import sys
import shutil
import importlib
import traceback
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent

passed = 0
warnings = 0
failed = 0


def report(status, title, detail=""):
    global passed, warnings, failed

    if status == "PASS":
        passed += 1
        symbol = "[PASS]"
    elif status == "WARN":
        warnings += 1
        symbol = "[WARN]"
    else:
        failed += 1
        symbol = "[FAIL]"

    print(f"{symbol} {title}")
    if detail:
        print(f"       {detail}")


def check_file(relative_path):
    path = ROOT / relative_path

    if path.exists():
        report("PASS", f"File exists: {relative_path}")
        return path

    report("FAIL", f"File missing: {relative_path}")
    return None


def check_package(package_name, import_name=None):
    import_name = import_name or package_name

    try:
        importlib.import_module(import_name)
        report("PASS", f"Package available: {package_name}")
    except Exception as error:
        report("FAIL", f"Package unavailable: {package_name}", str(error))


def check_csv(relative_path, required_columns=None):
    path = ROOT / relative_path

    if not path.exists():
        report("FAIL", f"CSV missing: {relative_path}")
        return None

    try:
        df = pd.read_csv(path)

        if df.empty:
            report("WARN", f"CSV is empty: {relative_path}")
            return df

        if required_columns:
            missing = [
                column for column in required_columns
                if column not in df.columns
            ]

            if missing:
                report(
                    "FAIL",
                    f"CSV schema incorrect: {relative_path}",
                    f"Missing columns: {missing}"
                )
                return df

        report(
            "PASS",
            f"CSV readable: {relative_path}",
            f"Rows: {len(df)}, Columns: {len(df.columns)}"
        )

        return df

    except Exception as error:
        report("FAIL", f"CSV read error: {relative_path}", str(error))
        return None


print("=" * 65)
print("ASSAM AGENTIC-AI FLOOD MANAGEMENT")
print("COMPLETE PROJECT HEALTH CHECK")
print("=" * 65)

print("\n1. PYTHON ENVIRONMENT")
print("-" * 65)

report("PASS", "Python executable", sys.executable)
report("PASS", "Python version", sys.version.split()[0])

packages = [
    ("pandas", "pandas"),
    ("numpy", "numpy"),
    ("scikit-learn", "sklearn"),
    ("joblib", "joblib"),
    ("streamlit", "streamlit"),
    ("matplotlib", "matplotlib"),
    ("Pillow", "PIL"),
    ("pytesseract", "pytesseract"),
    ("pdf2image", "pdf2image"),
]

for package, module in packages:
    check_package(package, module)


print("\n2. IMPORTANT PROJECT FILES")
print("-" * 65)

important_files = [
    "app.py",
    "src/extract_pdfs.py",
    "src/train_historical_impact_model.py",
    "src/agents/flood_agents.py",
    "models/historical_impact_classifier.joblib",
    "reports/historical_impact_model_evaluation.json",
    "data/processed/district_flood_history_2015_2025.csv",
    "data/processed/historical_flood_events_2015_2025_cleaned.csv",
    "data/raw/weather/guwahati_daily_rainfall_2015_2025.csv",
    "data/processed/guwahati_rainfall_features_2015_2025.csv",
    "data/interim/flood_memorandum_ocr_results.csv",
    "reports/zero_value_review.csv",
]

for file in important_files:
    check_file(file)


print("\n3. DISTRICT FLOOD DATASET")
print("-" * 65)

district_columns = [
    "year",
    "district",
    "villages_affected",
    "population_affected",
    "flood_deaths",
    "urban_flood_deaths",
    "landslide_deaths",
    "data_status",
]

district = check_csv(
    "data/processed/district_flood_history_2015_2025.csv",
    district_columns
)

if district is not None and not district.empty:
    report(
        "PASS" if district["district"].nunique() > 0 else "FAIL",
        "District names available",
        f"{district['district'].nunique()} unique districts"
    )

    report(
        "PASS" if district["year"].notna().all() else "WARN",
        "Year values checked",
        f"{district['year'].nunique()} distinct years"
    )

    numeric_columns = [
        "villages_affected",
        "population_affected",
        "flood_deaths",
        "urban_flood_deaths",
        "landslide_deaths",
    ]

    for column in numeric_columns:
        missing = district[column].isna().sum()
        negative = (district[column] < 0).sum()

        report(
            "PASS" if missing == 0 and negative == 0 else "WARN",
            f"Check {column}",
            f"Missing: {missing}, Negative: {negative}"
        )

    print("\n   Zero values by metric:")
    for column in numeric_columns:
        print(f"   {column}: {(district[column] == 0).sum()}")


print("\n4. RAINFALL DATASET")
print("-" * 65)

rainfall = check_csv(
    "data/raw/weather/guwahati_daily_rainfall_2015_2025.csv",
    ["date", "precipitation_mm", "location", "latitude",
     "longitude", "source"]
)

if rainfall is not None and not rainfall.empty:
    rainfall["date"] = pd.to_datetime(
        rainfall["date"], errors="coerce"
    )

    invalid_dates = rainfall["date"].isna().sum()
    negative_rainfall = (
        rainfall["precipitation_mm"] < 0
    ).sum()

    duplicate_dates = rainfall["date"].duplicated().sum()

    report(
        "PASS" if invalid_dates == 0 else "WARN",
        "Rainfall dates",
        f"Invalid dates: {invalid_dates}"
    )

    report(
        "PASS" if negative_rainfall == 0 else "WARN",
        "Rainfall values",
        f"Negative values: {negative_rainfall}"
    )

    report(
        "PASS" if duplicate_dates == 0 else "WARN",
        "Duplicate rainfall dates",
        str(duplicate_dates)
    )

    print(
        "   Date coverage:",
        rainfall["date"].min(),
        "to",
        rainfall["date"].max()
    )


print("\n5. HISTORICAL FLOOD EVENTS")
print("-" * 65)

events = check_csv(
    "data/processed/historical_flood_events_2015_2025_cleaned.csv"
)

if events is not None:
    report(
        "PASS" if len(events) > 0 else "FAIL",
        "Historical event records",
        f"{len(events)} records"
    )


print("\n6. ZERO-VALUE AUDIT")
print("-" * 65)

zero_report = check_csv("reports/zero_value_review.csv")

if zero_report is not None:
    if "review_required" in zero_report.columns:
        pending = zero_report["review_required"].fillna(False).sum()
        report(
            "WARN" if pending > 0 else "PASS",
            "Zero-value source verification",
            f"{pending} records still require review"
        )


print("\n7. DECISION TREE MODEL")
print("-" * 65)

model_path = ROOT / "models/historical_impact_classifier.joblib"

if model_path.exists():
    try:
        import joblib

        model = joblib.load(model_path)

        prediction = model.predict([[2025, 20, 15]])

        report(
            "PASS",
            "Model loaded and prediction executed",
            f"Test prediction: {prediction[0]}"
        )

    except Exception as error:
        report("FAIL", "Model test failed", str(error))
else:
    report("FAIL", "Model file not found")


print("\n8. FIVE-AGENT SYSTEM")
print("-" * 65)

try:
    sys.path.insert(0, str(ROOT / "src"))

    from agents.flood_agents import CoordinatorAgent

    coordinator = CoordinatorAgent()
    result = coordinator.run()

    expected_keys = [
        "data_messages",
        "rainfall_analysis",
        "district_assessment",
        "resource_recommendations",
    ]

    missing_keys = [
        key for key in expected_keys if key not in result
    ]

    if missing_keys:
        report(
            "FAIL",
            "Agent workflow output",
            f"Missing outputs: {missing_keys}"
        )
    else:
        report(
            "PASS",
            "Five-agent workflow executed",
            "All four expected output sections returned"
        )

        for key in expected_keys:
            value = result[key]
            count = len(value) if hasattr(value, "__len__") else 1
            print(f"   {key}: {count} items")

except Exception as error:
    report(
        "FAIL",
        "Five-agent workflow test failed",
        str(error)
    )


print("\n9. OCR AND PDF TOOLS")
print("-" * 65)

for tool in ["tesseract", "pdfinfo", "pdftoppm"]:
    location = shutil.which(tool)

    if location:
        report("PASS", f"{tool} available", location)
    else:
        report("WARN", f"{tool} not found in PATH")

print("\n10. STREAMLIT DASHBOARD")
print("-" * 65)

dashboard = ROOT / "app.py"

if dashboard.exists():
    report("PASS", "Dashboard source file exists")

    try:
        import ast

        ast.parse(dashboard.read_text(encoding="utf-8"))
        report("PASS", "Dashboard Python syntax valid")
    except Exception as error:
        report("FAIL", "Dashboard syntax error", str(error))


print("\n" + "=" * 65)
print("FINAL PROJECT HEALTH SUMMARY")
print("=" * 65)

print("PASSED CHECKS :", passed)
print("WARNINGS      :", warnings)
print("FAILED CHECKS :", failed)

if failed == 0 and warnings == 0:
    print("\nPROJECT CHECK: ALL TESTS PASSED")
elif failed == 0:
    print("\nPROJECT CHECK: WORKING WITH WARNINGS")
else:
    print("\nPROJECT CHECK: SOME CHECKS NEED ATTENTION")

print("\nNote: A successful health check does not prove")
print("that historical data or flood predictions are accurate.")
print("Source verification and model validation are separate tasks.")
print("=" * 65)
