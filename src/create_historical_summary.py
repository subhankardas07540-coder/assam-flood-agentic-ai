import pandas as pd
from pathlib import Path

source = Path("data/processed/historical_flood_events_2015_2025_cleaned.csv")
output = Path("reports/historical_flood_summary_2015_2025.csv")

df = pd.read_csv(source)

summary = (
    df.groupby("year", as_index=False)
    .agg(
        flood_waves=("event_name", "count"),
        villages_reported_across_waves=(
            "villages_affected", lambda s: s.sum(min_count=1)
        ),
        population_reported_across_waves=(
            "population_affected", lambda s: s.sum(min_count=1)
        ),
        waves_with_missing_population=(
            "population_affected", lambda s: s.isna().sum()
        ),
        recorded_flood_deaths=("deaths", lambda s: s.sum(min_count=1)),
        waves_with_missing_death_data=(
            "deaths", lambda s: s.isna().sum()
        ),
    )
)

output.parent.mkdir(parents=True, exist_ok=True)
summary.to_csv(output, index=False)

print(summary.to_string(index=False))
print(f"\nSaved summary to: {output}")
print(
    "\nReminder: wave totals can overlap and are not official annual "
    "totals or counts of unique people and villages."
)
