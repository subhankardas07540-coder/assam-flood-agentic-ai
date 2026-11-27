import pandas as pd
from pathlib import Path

records = [
    {
        "year": 2020,
        "event_name": "First wave",
        "start_date": "2020-05-22",
        "end_date": "2020-06-12",
        "districts_affected": 13,
        "villages_affected": 550,
        "population_affected": 492208,
        "human_lives_lost": 10,
        "deaths_note": "",
    },
    {
        "year": 2020,
        "event_name": "Second wave",
        "start_date": "2020-06-18",
        "end_date": "2020-09-04",
        "districts_affected": 30,
        "villages_affected": 5269,
        "population_affected": 5591974,
        "human_lives_lost": 105,
        "deaths_note": "",
    },
    {
        "year": 2020,
        "event_name": "Third wave",
        "start_date": "2020-09-06",
        "end_date": "2020-10-15",
        "districts_affected": 21,
        "villages_affected": 765,
        "population_affected": 424920,
        "human_lives_lost": 8,
        "deaths_note": "",
    },
    {
        "year": 2020,
        "event_name": "Fourth wave",
        "start_date": "2020-10-19",
        "end_date": "2020-10-28",
        "districts_affected": 3,
        "villages_affected": 42,
        "population_affected": 15740,
        "human_lives_lost": 1,
        "deaths_note": "",
    },
]

df = pd.DataFrame(records)
df["population_affected_lakh"] = df["population_affected"] / 100000
df["crop_area_affected_thousand_ha"] = None
df["source_file"] = "assam_flood_memorandum_2020.pdf"
df["source_page"] = 11
df["data_level"] = "event_summary"

out = Path("data/interim/historical_flood_events_2020.csv")
df.to_csv(out, index=False)

print("Saved:", out)
print("Records:", len(df))
print(df[[
    "event_name", "start_date", "end_date",
    "districts_affected", "villages_affected",
    "population_affected", "human_lives_lost"
]].to_string(index=False))
