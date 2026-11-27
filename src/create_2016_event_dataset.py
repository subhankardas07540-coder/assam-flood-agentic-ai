import pandas as pd
from pathlib import Path

project_root = Path(__file__).resolve().parents[1]

events = [
    {
        "year": 2016,
        "event_name": "First wave",
        "start_date": "2016-04-22",
        "end_date": "2016-05-05",
        "districts_affected": 7,
        "villages_affected": 363,
        "population_affected_lakh": 1.38,
        "human_lives_lost": 8,
    },
    {
        "year": 2016,
        "event_name": "Second wave",
        "start_date": "2016-05-18",
        "end_date": "2016-05-29",
        "districts_affected": 3,
        "villages_affected": 225,
        "population_affected_lakh": 1.41,
        "human_lives_lost": 0,
    },
    {
        "year": 2016,
        "event_name": "Third wave",
        "start_date": "2016-06-15",
        "end_date": "2016-08-05",
        "districts_affected": 25,
        "villages_affected": 4072,
        "population_affected_lakh": 37.65,
        "human_lives_lost": 36,
    },
]

df = pd.DataFrame(events)
df["source_file"] = "assam_flood_memorandum_2016.pdf"
df["source_page"] = 4
df["data_level"] = "event_summary"

output_path = project_root / "data" / "interim" / "historical_flood_events_2016.csv"
output_path.parent.mkdir(parents=True, exist_ok=True)
df.to_csv(output_path, index=False)

print("2016 historical event dataset created.")
print("Records:", len(df))
print(df[["event_name", "start_date", "end_date",
          "districts_affected", "villages_affected"]].to_string(index=False))
print("Saved to:", output_path)
