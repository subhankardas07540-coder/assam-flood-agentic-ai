
import pandas as pd
from pathlib import Path

# Project file paths
EVENTS_PATH = Path(
    "data/processed/historical_flood_events_2015_2025_cleaned.csv"
)
RAINFALL_PATH = Path(
    "data/raw/weather/guwahati_daily_rainfall_2015_2025.csv"
)
OUTPUT_PATH = Path(
    "reports/rainfall_before_historical_flood_events.csv"
)


def main():
    # Check input files
    if not EVENTS_PATH.exists():
        print(f"Events file not found: {EVENTS_PATH}")
        return

    if not RAINFALL_PATH.exists():
        print(f"Rainfall file not found: {RAINFALL_PATH}")
        return

    # Load historical flood-event records
    events = pd.read_csv(EVENTS_PATH)
    events["start_date"] = pd.to_datetime(
        events["start_date"], errors="coerce"
    )
    events["end_date"] = pd.to_datetime(
        events["end_date"], errors="coerce"
    )
    events["villages_affected"] = pd.to_numeric(
        events["villages_affected"], errors="coerce"
    )

    # Load daily rainfall estimates
    rainfall = pd.read_csv(RAINFALL_PATH)
    rainfall["date"] = pd.to_datetime(
        rainfall["date"], errors="coerce"
    )
    rainfall["precipitation_mm"] = pd.to_numeric(
        rainfall["precipitation_mm"], errors="coerce"
    )
    rainfall = rainfall.dropna(
        subset=["date", "precipitation_mm"]
    )
    rainfall = rainfall.drop_duplicates(subset=["date"])
    rainfall = rainfall.set_index("date").sort_index()

    rainfall_series = rainfall["precipitation_mm"]

    results = []

    for _, event in events.iterrows():
        start_date = event["start_date"]

        # Keep the event even if its date is invalid.
        result = {
            "year": event["year"],
            "event_name": event["event_name"],
            "start_date": start_date,
            "end_date": event["end_date"],
            "villages_affected": event["villages_affected"],
            "rainfall_location": "Guwahati",
            "rainfall_source": "Open-Meteo Historical Weather API",
            "rainfall_7d_before_mm": None,
            "rainfall_3d_before_mm": None,
            "rainfall_days_available": 0,
            "analysis_status": "review_needed",
        }

        if pd.isna(start_date):
            result["analysis_status"] = "missing_start_date"
            results.append(result)
            continue

        # Exclude the event start date itself.
        # Use only the seven calendar days before it.
        window_start = start_date - pd.Timedelta(days=7)
        window_end = start_date - pd.Timedelta(days=1)

        window = rainfall_series.loc[window_start:window_end]
        result["rainfall_days_available"] = int(window.notna().sum())

        # Only calculate totals when all 7 daily values are available.
        if len(window) == 7 and window.notna().all():
            result["rainfall_7d_before_mm"] = round(
                float(window.sum()), 2
            )
            result["analysis_status"] = "calculated"

        # Calculate a 3-day total only when all 3 days are available.
        window_3d = rainfall_series.loc[
            start_date - pd.Timedelta(days=3):
            start_date - pd.Timedelta(days=1)
        ]

        if len(window_3d) == 3 and window_3d.notna().all():
            result["rainfall_3d_before_mm"] = round(
                float(window_3d.sum()), 2
            )

        results.append(result)

    # Save a separate analysis file
    output = pd.DataFrame(results)
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    output.to_csv(OUTPUT_PATH, index=False)

    print("\nRAINFALL BEFORE HISTORICAL FLOOD EVENTS")
    print("=" * 45)
    print("Events analysed:", len(output))
    print(
        "Events with complete 7-day rainfall:",
        int(output["rainfall_7d_before_mm"].notna().sum()),
    )
    print(
        "Events needing review:",
        int((output["analysis_status"] != "calculated").sum()),
    )

    print("\nSample results:")
    print(
        output[
            [
                "year",
                "event_name",
                "start_date",
                "rainfall_7d_before_mm",
                "villages_affected",
                "analysis_status",
            ]
        ].head(10).to_string(index=False)
    )

    print("\nSaved to:", OUTPUT_PATH.resolve())
    print(
        "\nLIMITATION: Guwahati rainfall is not representative "
        "of all Assam districts."
    )
    print(
        "This is exploratory historical analysis, not a "
        "validated flood prediction model."
    )


if __name__ == "__main__":
    main()
