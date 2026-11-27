
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DATA_FILE = ROOT / "data" / "processed" / "district_flood_history_2015_2025.csv"
REPORT_DIR = ROOT / "reports"
REPORT_DIR.mkdir(exist_ok=True)

df = pd.read_csv(DATA_FILE)

required = {"year", "district"}
missing_columns = required - set(df.columns)
if missing_columns:
    raise ValueError(f"Required columns missing: {sorted(missing_columns)}")

df["year"] = pd.to_numeric(df["year"], errors="coerce")

if df["year"].isna().any():
    raise ValueError("Some year values are missing or invalid.")

# 1. District-year coverage
coverage = (
    df.groupby("district")["year"]
    .agg(
        years_reported="nunique",
        first_year="min",
        last_year="max"
    )
    .reset_index()
    .sort_values("district")
)
coverage.to_csv(REPORT_DIR / "district_year_coverage.csv", index=False)

# 2. Missing-value summary
missing = pd.DataFrame({
    "column": df.columns,
    "missing_count": df.isna().sum().values,
    "missing_percent": (df.isna().mean().values * 100).round(2)
})
missing.to_csv(REPORT_DIR / "district_missing_values.csv", index=False)

# 3. Duplicate district-year records
duplicates = df[
    df.duplicated(subset=["year", "district"], keep=False)
].sort_values(["year", "district"])
duplicates.to_csv(REPORT_DIR / "district_year_duplicates.csv", index=False)

# 4. District-name review list (no automatic merging)
name_review = [
    "Kamrup", "Kamrup (M)", "Kamrup Metropolitan",
    "Karbi Anglong", "Karbi Anglong East",
    "Karbi Anglong West", "West Karbi Anglong",
    "South Salmara", "South Salmara-Mankachar",
    "Karimganj", "Sribhumi"
]
name_rows = df[df["district"].isin(name_review)].sort_values(
    ["district", "year"]
)
name_rows.to_csv(REPORT_DIR / "district_name_review.csv", index=False)

# 5. Reported zero values
numeric_columns = [
    col for col in [
        "villages_affected", "population_affected", "flood_deaths",
        "urban_flood_deaths", "landslide_deaths"
    ]
    if col in df.columns
]

zero_rows = []
for col in numeric_columns:
    rows = df[df[col].eq(0)][["year", "district", col]].copy()
    if not rows.empty:
        rows["metric"] = col
        zero_rows.append(rows.rename(columns={col: "value"}))

zeros = (
    pd.concat(zero_rows, ignore_index=True)
    if zero_rows else
    pd.DataFrame(columns=["year", "district", "value", "metric"])
)
zeros.to_csv(REPORT_DIR / "district_reported_zeros.csv", index=False)

# 6. Large changes: consecutive years vs reporting gaps
change_rows = []

for col in ["villages_affected", "population_affected"]:
    if col not in df.columns:
        continue

    temp = df[["year", "district", col]].dropna().copy()
    temp = temp.sort_values(["district", "year"])

    grouped = temp.groupby("district")
    temp["previous_year"] = grouped["year"].shift(1)
    temp["previous_value"] = grouped[col].shift(1)

    temp["year_gap"] = temp["year"] - temp["previous_year"]

    # Ratios are not calculated when the previous value is zero.
    valid_previous = temp["previous_value"].notna() & temp["previous_value"].ne(0)
    temp["change_ratio"] = pd.NA
    temp.loc[valid_previous, "change_ratio"] = (
        temp.loc[valid_previous, col] /
        temp.loc[valid_previous, "previous_value"]
    )

    temp["change_type"] = temp["year_gap"].map(
        lambda gap: (
            "consecutive_year"
            if gap == 1
            else "reporting_gap"
        )
    )

    temp["review_reason"] = "No large change threshold crossed"

    flagged = (
        temp["change_ratio"].ge(10) |
        temp["change_ratio"].le(0.1)
    )

    temp.loc[flagged, "review_reason"] = (
        "Large change: review original source; not a confirmed error"
    )

    # Keep all comparisons for transparency.
    temp["metric"] = col
    change_rows.append(temp)

changes = (
    pd.concat(change_rows, ignore_index=True)
    if change_rows else
    pd.DataFrame()
)

changes.to_csv(
    REPORT_DIR / "district_year_change_comparisons.csv",
    index=False
)

# Separate files for flagged changes
flagged_changes = changes[
    changes["review_reason"].str.startswith("Large change")
].copy()

flagged_changes.to_csv(
    REPORT_DIR / "district_large_changes_review.csv",
    index=False
)

consecutive_flags = flagged_changes[
    flagged_changes["change_type"] == "consecutive_year"
]
gap_flags = flagged_changes[
    flagged_changes["change_type"] == "reporting_gap"
]

# 7. Summary
summary = [
    ("Total records", len(df)),
    ("Unique district names", df["district"].nunique()),
    ("Years covered", df["year"].nunique()),
    ("Duplicate district-year rows", len(duplicates)),
    ("Records with at least one missing value", int(df.isna().any(axis=1).sum())),
    ("Reported zero values", len(zeros)),
    ("All large changes flagged", len(flagged_changes)),
    ("Large changes in consecutive years", len(consecutive_flags)),
    ("Large changes across reporting gaps", len(gap_flags)),
]

summary_df = pd.DataFrame(summary, columns=["audit_item", "value"])
summary_df.to_csv(
    REPORT_DIR / "district_data_quality_summary.csv",
    index=False
)

print("\nDISTRICT DATA AUDIT COMPLETED")
print("=" * 48)
print(summary_df.to_string(index=False))
print("\nReports saved in:", REPORT_DIR)
