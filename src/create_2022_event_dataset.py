import pandas as pd
from pathlib import Path

records = [
    {
        "year": 2022,
        "event_name": "First wave",
        "start_date": "2022-04-06",
        "end_date": "2022-06-12",
        "districts_affected": 33,
        "villages_affected": 4273,
        "population_affected": 1039412,
        "deaths": 33,
    },
    {
        "year": 2022,
        "event_name": "Second wave",
        "start_date": "2022-06-13",
        "end_date": "2022-09-16",
        "districts_affected": 34,
        "villages_affected": 9329,
        "population_affected": 8770186,
        "deaths": 148,
    },
    {
        "year": 2022,
        "event_name": "Third wave",
        "start_date": "2022-10-07",
        "end_date": "2022-10-28",
        "districts_affected": 15,
        "villages_affected": 514,
        "population_affected": 84713,
        "deaths": 0,
    },
]

df = pd.DataFrame(records)
df["source_file"] = "assam_flood_memorandum_2022.pdf"
df["source_page"] = 10
df["data_level"] = "event_summary"

output = Path("data/interim/historical_flood_events_2022.csv")
df.to_csv(output, index=False)

print(df.to_string(index=False))
print(f"\nSaved {len(df)} records to {output}")
