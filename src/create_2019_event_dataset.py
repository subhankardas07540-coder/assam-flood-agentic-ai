import pandas as pd
from pathlib import Path

records = [
    {
        "year": 2019,
        "event_name": "First wave",
        "start_date": "2019-05-03",
        "end_date": "2019-06-11",
        "districts_affected": 6,
        "villages_affected": 89,
        "population_affected": 59896,
        "human_lives_lost": 0,
        "deaths_note": "Nil reported",
    },
    {
        "year": 2019,
        "event_name": "Second wave",
        "start_date": "2019-06-16",
        "end_date": "2019-09-02",
        "districts_affected": 32,
        "villages_affected": 6322,
        "population_affected": 7298899,
        "human_lives_lost": 99,
        "deaths_note": "Floods, landslides and flash floods combined",
    },
    {
        "year": 2019,
        "event_name": "Third wave",
        "start_date": "2019-09-13",
        "end_date": "",
        "districts_affected": 4,
        "villages_affected": 165,
        "population_affected": 58022,
        "human_lives_lost": 2,
        "deaths_note": "Source says 'till date'; end date unknown",
    },
]

df = pd.DataFrame(records)
df["population_affected_lakh"] = df["population_affected"] / 100000
df["crop_area_affected_thousand_ha"] = None
df["source_file"] = "assam_flood_memorandum_2019.pdf"
df["source_page"] = 9
df["data_level"] = "event_summary"

out = Path("data/interim/historical_flood_events_2019.csv")
df.to_csv(out, index=False)

print("Saved:", out)
print("Records:", len(df))
print(df[[
    "event_name", "start_date", "end_date",
    "districts_affected", "villages_affected",
    "population_affected", "human_lives_lost"
]].to_string(index=False))
