import pandas as pd
from pathlib import Path

records_2024 = [
    {
        "year": 2024, "event_name": "First wave",
        "start_date": "2024-05-28", "end_date": "2024-06-13",
        "districts_affected": 14, "revenue_circles_affected": 31,
        "villages_affected": 951, "population_affected": 761395,
        "deaths": 25, "urban_flood_deaths": 1, "landslide_deaths": 1,
    },
    {
        "year": 2024, "event_name": "Second wave",
        "start_date": "2024-06-16", "end_date": "2024-09-11",
        "districts_affected": 34, "revenue_circles_affected": 152,
        "villages_affected": 7380, "population_affected": 3769861,
        "deaths": 83, "urban_flood_deaths": 1, "landslide_deaths": 9,
    },
    {
        "year": 2024, "event_name": "Third wave",
        "start_date": "2024-10-06", "end_date": "2024-10-15",
        "districts_affected": 7, "revenue_circles_affected": 9,
        "villages_affected": 65, "population_affected": 10512,
        "deaths": 0, "urban_flood_deaths": 0, "landslide_deaths": 1,
    },
]

records_2025 = [
    {
        "year": 2025, "event_name": "First wave",
        "start_date": "2025-05-31", "end_date": "2025-07-22",
        "districts_affected": 26, "revenue_circles_affected": 94,
        "villages_affected": 2630, "population_affected": 1041123,
        "deaths": 24, "urban_flood_deaths": 0,
        "landslide_deaths": pd.NA,
    },
    {
        "year": 2025, "event_name": "Second wave",
        "start_date": "2025-08-07", "end_date": "2025-09-05",
        "districts_affected": 11, "revenue_circles_affected": 30,
        "villages_affected": 412, "population_affected": 45930,
        "deaths": 0, "urban_flood_deaths": 1,
        "landslide_deaths": pd.NA,
    },
    {
        "year": 2025, "event_name": "Third wave",
        "start_date": "2025-09-12", "end_date": "2025-10-13",
        "districts_affected": 11, "revenue_circles_affected": 28,
        "villages_affected": 468, "population_affected": 108232,
        "deaths": 2, "urban_flood_deaths": 0,
        "landslide_deaths": pd.NA,
    },
]

for year, records in [(2024, records_2024), (2025, records_2025)]:
    df = pd.DataFrame(records)
    df["source_file"] = (
        "assam_flood_memorandum_2024_.pdf"
        if year == 2024 else "assam_flood_memorandum_2025.pdf"
    )
    df["source_page"] = 12 if year == 2024 else 13
    df["data_level"] = "event_summary"

    output = Path(f"data/interim/historical_flood_events_{year}.csv")
    df.to_csv(output, index=False)
    print(f"\nSaved {len(df)} records to {output}")
    print(df.to_string(index=False))

print(
    "\nNote: 2025 landslide deaths were reported for the whole season, "
    "not separately for each wave, so the wave-level values remain missing."
)
