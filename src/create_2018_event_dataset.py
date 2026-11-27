import pandas as pd
from pathlib import Path

output = Path("data/interim/historical_flood_events_2018.csv")
output.parent.mkdir(parents=True, exist_ok=True)

records = [
    {
        "year": 2018,
        "event_name": "First wave",
        "start_date": "2018-06-13",
        "end_date": "2018-07-17",
        "districts_affected": 21,
        "villages_affected": 1224,
        "population_affected": 1017968,
        "deaths": 31,
        "crop_area_affected_ha": 12884.0,
    },
    {
        "year": 2018,
        "event_name": "Second wave",
        "start_date": "2018-07-28",
        "end_date": "2018-10-04",
        "districts_affected": 16,
        "villages_affected": 898,
        "population_affected": 387083,
        "deaths": 14,
        "crop_area_affected_ha": 35289.90,
    },
]

df = pd.DataFrame(records)
df["source_file"] = "assam_flood_memorandum_2018.pdf"
df["source_page"] = 4
df["data_level"] = "event_summary"

df.to_csv(output, index=False)

print("Saved:", output)
print("Total flood events:", len(df))
print(df.to_string(index=False))
