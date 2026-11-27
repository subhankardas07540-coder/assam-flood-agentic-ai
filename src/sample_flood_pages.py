from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_CSV = BASE_DIR / "data" / "interim" / "flood_memorandum_combined_text.csv"
INDEX_CSV = BASE_DIR / "data" / "interim" / "flood_page_index.csv"
OUTPUT_CSV = BASE_DIR / "data" / "interim" / "flood_page_review_sample.csv"

pages = pd.read_csv(INPUT_CSV).fillna({"combined_text": ""})
index = pd.read_csv(INDEX_CSV).fillna({"categories": "", "text_preview": ""})

# Select a few pages per year that appear to contain district tables.
index["year"] = index["source_file"].str.extract(r"(20\d{2})")
index["page_number"] = pd.to_numeric(index["page_number"], errors="coerce")

keywords = (
    "affected_population",
    "rainfall",
    "agriculture",
    "housing_damage",
    "relief",
    "river_levels",
)

selected = []

for year, group in index.groupby("year", sort=True):
    if pd.isna(year):
        continue

    # Prefer pages that mention district-wise statistics and useful categories.
    candidates = group[
        group["candidate_for_review"].astype(str).str.lower().isin(["true", "1"])
        & group["categories"].str.contains(
            "|".join(keywords), case=False, na=False
        )
    ]

    selected.append(candidates.head(3))

sample = pd.concat(selected, ignore_index=True) if selected else index.head(0)

# Attach full text for human review.
sample = sample.merge(
    pages[["source_file", "page_number", "combined_text"]],
    on=["source_file", "page_number"],
    how="left"
)

sample.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")

print("Sample review file created.")
print("Selected pages:", len(sample))
print("\nSelected pages by year:")
print(sample.groupby("year").size().to_string())
print("\nSample locations:")
print(
    sample[["source_file", "page_number", "categories"]]
    .to_string(index=False)
)
print("\nSaved to:", OUTPUT_CSV)
