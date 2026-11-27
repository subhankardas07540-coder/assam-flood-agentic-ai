import pandas as pd
from pathlib import Path

source = Path("data/interim/historical_flood_events_2015_2025.csv")
output = Path("data/processed/historical_flood_events_2015_2025_cleaned.csv")

df = pd.read_csv(source)

# Standardize population to number of people.
population = df["population_affected"].copy()
population_lakh = df["population_affected_lakh"]
df["population_affected"] = population.where(
    population.notna(),
    population_lakh * 100000
)

# Standardize reported deaths without replacing missing values with zero.
df["deaths"] = df["deaths"].where(
    df["deaths"].notna(),
    df["human_lives_lost"]
)

# Standardize crop area to hectares.
crop_area = df["crop_area_affected_ha"].copy()
df["crop_area_affected_ha"] = crop_area.where(
    crop_area.notna(),
    df["crop_area_affected_thousand_ha"] * 1000
)

# Preserve separately reported death categories.
for column in ["landslide_deaths", "urban_flood_deaths"]:
    if column not in df.columns:
        df[column] = pd.NA

columns = [
    "year", "event_name", "start_date", "end_date",
    "districts_affected", "revenue_circles_affected",
    "villages_affected", "population_affected", "deaths",
    "urban_flood_deaths", "landslide_deaths",
    "crop_area_affected_ha", "source_file", "source_page",
    "data_level"
]

cleaned = df[columns].copy()
cleaned.to_csv(output, index=False)

print("Saved:", output)
print("Total records:", len(cleaned))
print("\nRecords by year:")
print(cleaned.groupby("year").size().to_string())
print("\nMissing values:")
print(cleaned.isna().sum().to_string())

print("\n2024–2025 death categories:")
print(
    cleaned.loc[
        cleaned["year"].isin([2024, 2025]),
        ["year", "event_name", "deaths",
         "urban_flood_deaths", "landslide_deaths"]
    ].to_string(index=False)
)
