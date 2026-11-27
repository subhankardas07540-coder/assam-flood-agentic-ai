import pandas as pd
import shutil
from pathlib import Path

path = Path("data/processed/district_flood_history_2015_2025.csv")
backup = path.with_name(
    path.stem + ".before_karimganj_2021_addition.bak"
)

df = pd.read_csv(path)

exists = (
    df["year"].eq(2021)
    & df["district"].astype(str).str.strip().eq("Karimganj")
)

if exists.any():
    print("Karimganj 2021 already exists; no changes made.")
else:
    if not backup.exists():
        shutil.copy2(path, backup)

    row = {column: float("nan") for column in df.columns}
    row.update({
        "year": 2021,
        "district": "Karimganj",
        "flood_deaths": 0,
        "landslide_deaths": 1,
        "data_status": "transcribed_from_official_table",
    })

    df = pd.concat([df, pd.DataFrame([row])], ignore_index=True)
    df.to_csv(path, index=False)

    print("Added Karimganj 2021.")
    print(f"Backup: {backup}")

print("\n2021 death records:")
check = df[
    df["year"].eq(2021)
    & df["district"].isin([
        "Goalpara", "Barpeta", "Kamrup",
        "Kamrup Metropolitan", "Morigaon", "Karimganj"
    ])
]
print(check[
    ["district", "flood_deaths", "landslide_deaths"]
].to_string(index=False))