import pandas as pd
from pathlib import Path

files = [
    Path(f"data/interim/historical_flood_events_{year}.csv")
    for year in range(2015, 2026)
]

datasets = []
for file in files:
    if not file.exists():
        raise FileNotFoundError(f"Required dataset not found: {file}")
    datasets.append(pd.read_csv(file))

combined = pd.concat(datasets, ignore_index=True, sort=False)

combined["start_date"] = pd.to_datetime(
    combined["start_date"], errors="raise"
)
combined["end_date"] = pd.to_datetime(
    combined["end_date"], errors="coerce"
)

invalid_dates = (
    combined["end_date"].notna()
    & (combined["end_date"] < combined["start_date"])
)
if invalid_dates.any():
    raise ValueError("An event has an end date before its start date.")

if combined.duplicated(subset=["year", "event_name"]).any():
    raise ValueError("Duplicate year/event-name records found.")

output = Path("data/interim/historical_flood_events_2015_2025.csv")
combined.to_csv(output, index=False, date_format="%Y-%m-%d")

print("Combined dataset saved:", output)
print("Total records:", len(combined))
print("\nRecords by year:")
print(combined.groupby("year").size().to_string())
print("\nDate validation: passed")
print("\nMissing values:")
print(combined.isna().sum().to_string())
