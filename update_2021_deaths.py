
import pandas as pd
import shutil
from pathlib import Path

path = Path("data/processed/district_flood_history_2015_2025.csv")
backup = path.with_name(path.stem + ".before_2021_death_correction.bak")

shutil.copy2(path, backup)
df = pd.read_csv(path)

corrections = {
    "Goalpara": (1, 0),
    "Barpeta": (1, 0),
    "Kamrup": (1, 0),
    "Kamrup Metropolitan": (0, 4),
    "Morigaon": (5, 0),
    "Karimganj": (0, 1),
}

for district, (flood, landslide) in corrections.items():
    mask = (
        df["year"].eq(2021)
        & df["district"].astype(str).str.strip().str.casefold().eq(district.casefold())
    )

    if mask.sum() != 1:
        print(f"NOT UPDATED — check district name: {district}")
        continue

    df.loc[mask, "flood_deaths"] = flood
    df.loc[mask, "landslide_deaths"] = landslide
    df.loc[mask, "data_status"] = "transcribed_from_official_table"
    print(f"Updated: {district} — flood={flood}, landslide={landslide}")

df.to_csv(path, index=False)

print(f"\nBackup saved: {backup}")
print("Source: Assam flood memorandum 2021, page 19")
