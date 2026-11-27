
import pandas as pd
from pathlib import Path

# Project paths
DATA_PATH = Path("data/processed/historical_flood_events_2015_2025_cleaned.csv")

def main():
    if not DATA_PATH.exists():
        print(f"Dataset not found: {DATA_PATH}")
        return

    df = pd.read_csv(DATA_PATH)

    # Ensure village impact is numeric
    df["villages_affected"] = pd.to_numeric(
        df["villages_affected"], errors="coerce"
    )

    # Keep rows with a recorded village impact
    df = df.dropna(subset=["villages_affected"]).copy()

    # Exploratory historical impact categories.
    # These are not official flood-risk levels or forecasts.
    df["impact_category"] = pd.cut(
        df["villages_affected"],
        bins=[-float("inf"), 657.5, 3736.5, float("inf")],
        labels=["Low recorded impact", "Moderate recorded impact",
                "High recorded impact"],
        include_lowest=True
    )

    print("\nASSAM HISTORICAL FLOOD IMPACT BASELINE")
    print("=" * 45)
    print(f"Events with recorded village impact: {len(df)}")
    print("\nCategory counts:")
    print(df["impact_category"].value_counts(sort=False).to_string())

    print("\nHistorical event classifications:")
    print(
        df[["year", "event_name", "villages_affected", "impact_category"]]
        .sort_values(["year", "villages_affected"])
        .to_string(index=False)
    )

    output_path = Path("reports/historical_flood_impact_categories.csv")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)

    print(f"\nSaved results to: {output_path}")
    print("\nIMPORTANT: This is a retrospective classification baseline,")
    print("not a live or advance flood prediction model.")

if __name__ == "__main__":
    main()
