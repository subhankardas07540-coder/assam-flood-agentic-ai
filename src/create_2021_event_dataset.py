import pandas as pd
from pathlib import Path

records = [
    {
        "year": 2021,
        "event_name": "1st wave",
        "start_date": "2021-06-01",
        "end_date": "2021-06-13",
        "districts_affected": 12,
        "villages_affected": 114,
        "population_affected": 41262,
        "deaths": 0,
    },
    {
        "year": 2021,
        "event_name": "2nd wave",
        "start_date": "2021-06-23",
        "end_date": "2021-08-03",
        "districts_affected": 15,
        "villages_affected": 359,
        "population_affected": 24076,
        "deaths": 8,
    },
    {
        "year": 2021,
        "event_name": "3rd wave",
        "start_date": "2021-08-13",
        "end_date": "2021-09-18",
        "districts_affected": 27,
        "villages_affected": 2144,
        "population_affected": 893837,
        "deaths": 0,
    },
]

df = pd.DataFrame(records)
df["source_file"] = "assam_flood_memorandum_2021.pdf"
df["source_page"] = 11
df["data_level"] = "event_summary"

output = Path("data/interim/historical_flood_events_2021.csv")
df.to_csv(output, index=False)

print(df.to_string(index=False))
print(f"\nSaved {len(df)} flood-wave records to {output}")
