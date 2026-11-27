from pathlib import Path
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
INTERIM_DIR = BASE_DIR / "data" / "interim"

original_path = INTERIM_DIR / "flood_memorandum_extracted_text.csv"
ocr_path = INTERIM_DIR / "flood_memorandum_ocr_results.csv"
output_path = INTERIM_DIR / "flood_memorandum_combined_text.csv"

# Load the original extraction and OCR results separately.
original = pd.read_csv(original_path)
ocr = pd.read_csv(ocr_path)

# Normalize text columns without filling numeric columns with strings.
original["text"] = original["text"].fillna("").astype(str)
ocr["ocr_text"] = ocr["ocr_text"].fillna("").astype(str)

# Preserve original text wherever it exists; use OCR only when it is empty.
combined = original.merge(
    ocr[["source_file", "page_number", "ocr_text", "status"]],
    on=["source_file", "page_number"],
    how="left"
)

combined["original_text"] = combined["text"]
combined["ocr_text"] = combined["ocr_text"].fillna("")
combined["combined_text"] = combined["original_text"].where(
    combined["original_text"].str.strip().ne(""),
    combined["ocr_text"]
)

combined["text_source"] = "original"
combined.loc[
    combined["original_text"].str.strip().eq("")
    & combined["combined_text"].str.strip().ne(""),
    "text_source"
] = "ocr"

combined["combined_text_length"] = (
    combined["combined_text"].str.len()
)

# Save as a new file; do not overwrite the source CSVs.
combined.to_csv(output_path, index=False, encoding="utf-8-sig")

print("Combined dataset created successfully.")
print("Total pages:", len(combined))
print("\nText source counts:")
print(combined["text_source"].value_counts().to_string())
print("\nPages with usable text:", int(
    combined["combined_text"].str.strip().ne("").sum()
))
print("Pages still without text:", int(
    combined["combined_text"].str.strip().eq("").sum()
))
print("Output:", output_path)
