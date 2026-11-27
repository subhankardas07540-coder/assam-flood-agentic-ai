from pathlib import Path
import pandas as pd
import re

BASE_DIR = Path(__file__).resolve().parent.parent
INPUT_CSV = BASE_DIR / "data" / "interim" / "flood_memorandum_combined_text.csv"
OUTPUT_CSV = BASE_DIR / "data" / "interim" / "flood_page_index.csv"

df = pd.read_csv(INPUT_CSV)
df["combined_text"] = df["combined_text"].fillna("").astype(str)

# Categories help us locate relevant pages; they do not verify data values.
categories = {
    "district_statistics": [
        "district", "district-wise", "district wise"
    ],
    "rainfall": [
        "rainfall", "precipitation", "mm of rain"
    ],
    "river_levels": [
        "river level", "water level", "gauge level", "discharge"
    ],
    "affected_population": [
        "population affected", "people affected", "persons affected",
        "villages affected", "affected villages"
    ],
    "agriculture": [
        "crop damage", "agricultural area", "hectare", "agriculture"
    ],
    "housing_damage": [
        "houses damaged", "fully damaged", "partially damaged",
        "kutcha houses", "pucca houses"
    ],
    "relief": [
        "relief camp", "people accommodated", "search and rescue"
    ],
    "embankments": [
        "embankment", "breach", "erosion"
    ],
    "financial_assistance": [
        "financial assistance", "rs. in crore", "amount required",
        "assistance sought"
    ],
}

records = []

for _, row in df.iterrows():
    text = row["combined_text"]
    lower = text.lower()

    matched = [
        category
        for category, terms in categories.items()
        if any(term in lower for term in terms)
    ]

    # Store a short preview so a person can review candidate pages.
    preview = re.sub(r"\s+", " ", text).strip()[:350]

    records.append({
        "source_file": row["source_file"],
        "page_number": row["page_number"],
        "text_source": row["text_source"],
        "text_length": len(text),
        "categories": "; ".join(matched),
        "candidate_for_review": bool(matched),
        "text_preview": preview,
    })

index = pd.DataFrame(records)
index.to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")

print("Page index created.")
print("Total pages:", len(index))
print("Pages flagged for review:", int(index["candidate_for_review"].sum()))
print("\nPages by category:")
for category in categories:
    count = index["categories"].str.contains(
        category, regex=False, na=False
    ).sum()
    print(f"{category}: {count}")

print("\nSample candidate pages:")
print(
    index.loc[index["candidate_for_review"],
              ["source_file", "page_number", "categories", "text_preview"]]
    .head(8)
    .to_string(index=False, max_colwidth=100)
)

print("\nSaved to:", OUTPUT_CSV)
