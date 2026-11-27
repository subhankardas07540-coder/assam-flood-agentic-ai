from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent.parent
output = base / "data" / "interim" / "historical_flood_events_2015.csv"

# Transcribed from the 2015 memorandum, page 2.
# These are event-level summaries, not daily training observations.
records = [
    {
        "year": 2015,
        "event_name": "First wave",
        "start_date": "2015-06-02",
        "end_date": "2015-06-25",
        "districts_affected": 20,
        "villages_affected": 989,
        "population_affected_lakh": 4.55,
        "human_lives_lost": 5,
        "crop_area_affected_thousand_ha": 21.26,
        "source_file": "assam_flood_memorandum_2015.pdf",
        "source_page": 2,
        "data_level": "event_summary"
    },
    {
        "year": 2015,
        "event_name": "Second wave",
        "start_date": "2015-06-27",
        "end_date": "2015-07-31",
        "districts_affected": 11,
        "villages_affected": 444,
        "population_affected_lakh": 2.32,
        "human_lives_lost": 2,
        "crop_area_affected_thousand_ha": 24.39,
        "source_file": "assam_flood_memorandum_2015.pdf",
        "source_page": 2,
        "data_level": "event_summary"
    },
    {
        "year": 2015,
        "event_name": "Third wave",
        "start_date": "2015-08-05",
        "end_date": "2015-08-09",
        "districts_affected": 1,
        "villages_affected": 5,
        "population_affected_lakh": None,
        "human_lives_lost": 0,
        "crop_area_affected_thousand_ha": 0.53,
        "source_file": "assam_flood_memorandum_2015.pdf",
        "source_page": 2,
        "data_level": "event_summary"
    },
    {
        "year": 2015,
        "event_name": "Fourth wave",
        "start_date": "2015-08-13",
        "end_date": "2015-09-17",
        "districts_affected": 25,
        "villages_affected": 4695,
        "population_affected_lakh": 36.41,
        "human_lives_lost": 57,
        "crop_area_affected_thousand_ha": 329.42,
        "source_file": "assam_flood_memorandum_2015.pdf",
        "source_page": 2,
        "data_level": "event_summary"
    },
    {
        "year": 2015,
        "event_name": "Fifth wave",
        "start_date": "2015-09-21",
        "end_date": "2015-09-28",
        "districts_affected": 4,
        "villages_affected": 51,
        "population_affected_lakh": 0.24,
        "human_lives_lost": 2,
        "crop_area_affected_thousand_ha": 2.55,
        "source_file": "assam_flood_memorandum_2015.pdf",
        "source_page": 2,
        "data_level": "event_summary"
    },
]

df = pd.DataFrame(records)
df.to_csv(output, index=False, encoding="utf-8-sig")

print("Historical event dataset created.")
print("Records:", len(df))
print("Missing population values:", int(df["population_affected_lakh"].isna().sum()))
print("\nEvent summary:")
print(df[[
    "event_name", "start_date", "end_date",
    "districts_affected", "villages_affected"
]].to_string(index=False))
print("\nSaved to:", output)
print("\nReminder: This event-level dataset is not ready for daily flood prediction training.")
