import pandas as pd
from pathlib import Path

output = Path("data/interim/historical_flood_events_2017.csv")
output.parent.mkdir(parents=True, exist_ok=True)

records = [
    {
        "year": 2017,
        "event_name": "First wave",
        "start_date": "2017-03-31",
        "end_date": "2017-04-27",
        "districts_affected": 4,
        "villages_affected": 18,
        "population_affected": 5692,
        "deaths": 1,
        "crop_area_affected_ha": 6446.26,
    },
    {
        "year": 2017,
        "event_name": "Second wave",
        "start_date": "2017-05-17",
        "end_date": "2017-07-19",
        "districts_affected": 29,
        "villages_affected": 4023,
        "population_affected": 2531088,
        "deaths": 83,
        "crop_area_affected_ha": 205695.93,
    },
    {
        "year": 2017,
        "event_name": "Third wave",
        "start_date": "2017-08-10",
        "end_date": "2017-09-30",
        "districts_affected": 28,
        "villages_affected": 4663,
        "population_affected": 4808770,
        "deaths": 76,
        "crop_area_affected_ha": 271373.63,
    },
    {
        "year": 2017,
        "event_name": "Fourth wave",
        "start_date": "2017-10-01",
        "end_date": "2017-10-05",
        "districts_affected": 6,
        "villages_affected": 118,
        "population_affected": 92168,
        "deaths": 0,
        "crop_area_affected_ha": 1294.22,
    },
]

df = pd.DataFrame(records)
df["source_file"] = "assam_flood_memorandum_2017.pdf"
df["source_page"] = 4
df["data_level"] = "event_summary"

df.to_csv(output, index=False)
print("Saved:", output)
print("Total flood events:", len(df))
print(df.to_string(index=False))
