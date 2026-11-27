from pathlib import Path
import pandas as pd

base_dir = Path(__file__).resolve().parent.parent
csv_path = base_dir / "data" / "interim" / "flood_memorandum_ocr_results.csv"

df = pd.read_csv(csv_path).fillna("")

print("Total OCR records:", len(df))
print("\nOCR status counts:")
print(df["status"].value_counts().to_string())

print("\n--- Sample OCR pages ---")
samples = df[df["ocr_text"].astype(str).str.strip().str.len() > 100]

for _, row in samples.head(5).iterrows():
    print("\n" + "=" * 70)
    print("File:", row["source_file"])
    print("Page:", row["page_number"])
    print("Characters:", row["ocr_text_length"])
    print("-" * 70)
    print(str(row["ocr_text"])[:1200])

print("\n--- Keyword counts across OCR text ---")
all_text = " ".join(df["ocr_text"].astype(str)).lower()

keywords = [
    "district", "rainfall", "river", "affected",
    "village", "population", "damage", "embankment",
    "relief camp", "hectare"
]

for word in keywords:
    print(f"{word}: {all_text.count(word)}")
