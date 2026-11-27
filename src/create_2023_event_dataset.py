import pandas as pd
from pathlib import Path

records = [
    {
        "year": 2023,
        "event_name": "First wave",
        "start_date": "2023-06-11",
        "end_date": "2023-07-31",
        "districts_affected": 30,
        "revenue_circles_affected": 107,
        "villages_affected": 3641,
        "population_affected": 909770,
        "deaths": 10,
        "landslide_deaths": 1,
    },
    {
        "year": 2023,
        "event_name": "Second wave",
        "start_date": "2023-08-03",
        "end_date": "2023-09-13",
        "districts_affected": 25,
        "revenue_circles_affected": 93,
        "villages_affected": 2071,
        "population_affected": 672455,
        "deaths": 8,
        "landslide_deaths": 0,
    },
    {
        "year": 2023,
        "event_name": "Third wave",
        "start_date": "2023-10-04",
        "end_date": "2023-10-10",
        "districts_affected": 4,
        "revenue_circles_affected": 7,
        "villages_affected": 24,
        "population_affected": 4136,
        "deaths": 0,
        "landslide_deaths": 0,
    },
]

df = pd.DataFrame(records)
df["source_file"] = "assam_flood_memorandum_2023.pdf"
df["source_page"] = 10
df["data_level"] = "event_summary"

output = Path("data/interim/historical_flood_events_2023.csv")
df.to_csv(output, index=False)

print(df.to_string(index=False))
print(f"\nSaved {len(df)} records to {output}")
