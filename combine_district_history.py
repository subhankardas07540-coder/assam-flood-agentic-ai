import pandas as pd
from pathlib import Path

base = Path("data/processed")
files = [
    "district_flood_population_deaths_2015.csv",
    "district_flood_impact_2017.csv",
    "district_flood_impact_2018_review.csv",
    "district_flood_impact_2019_review.csv",
    "district_flood_impact_2020_review.csv",
    "district_flood_impact_2021_review.csv",
    "district_flood_impact_2022_extracted.csv",
    "district_flood_impact_2023_extracted.csv",
    "district_flood_impact_2024_extracted.csv",
    "district_flood_impact_2025.csv",
]

frames = []
for filename in files:
    path = base / filename
    if path.exists():
        df = pd.read_csv(path)
        df.columns = df.columns.str.strip()
        frames.append(df)

data = pd.concat(frames, ignore_index=True, sort=False)

death_files = [
    "district_flood_deaths_2020_review.csv",
    "district_flood_deaths_2024.csv",
    "district_flood_deaths_2025.csv",
]
death_frames = []
for filename in death_files:
    path = base / filename
    if path.exists():
        death_frames.append(pd.read_csv(path))

if death_frames:
    deaths = pd.concat(death_frames, ignore_index=True, sort=False)
    death_cols = [
        c for c in ["year", "district", "flood_deaths",
                    "urban_flood_deaths", "landslide_deaths"]
        if c in deaths.columns
    ]
    deaths = deaths[death_cols].drop_duplicates(
        subset=["year", "district"], keep="last"
    )
    data = data.merge(
        deaths, on=["year", "district"], how="outer", suffixes=("", "_death")
    )
    for col in ["flood_deaths", "urban_flood_deaths", "landslide_deaths"]:
        extra = col + "_death"
        if extra in data.columns:
            if col not in data.columns:
                data[col] = data[extra]
            else:
                data[col] = data[col].combine_first(data[extra])
            data.drop(columns=[extra], inplace=True)

for col in [
    "year", "villages_affected", "population_affected",
    "flood_deaths", "urban_flood_deaths", "landslide_deaths"
]:
    if col not in data.columns:
        data[col] = pd.NA
    data[col] = pd.to_numeric(data[col], errors="coerce")

if "data_status" not in data.columns:
    data["data_status"] = ""
data["data_status"] = data["data_status"].fillna("Status not specified")

data = data.dropna(subset=["year", "district"])
data["year"] = data["year"].astype(int)
data["district"] = data["district"].astype(str).str.strip()
data = data.drop_duplicates(subset=["year", "district"], keep="last")

columns = [
    "year", "district", "villages_affected", "population_affected",
    "flood_deaths", "urban_flood_deaths", "landslide_deaths", "data_status"
]
data[columns].sort_values(["year", "district"]).to_csv(
    base / "district_flood_history_2015_2025.csv", index=False
)

print("Created data/processed/district_flood_history_2015_2025.csv")
print("Years present:", sorted(data["year"].unique().tolist()))
print("Rows:", len(data))
print("Reminder: years without district source files are not fabricated.")
