from pathlib import Path
import pandas as pd
from pdf2image import convert_from_path
import pytesseract

BASE_DIR = Path(__file__).resolve().parent.parent
PDF_DIR = BASE_DIR / "data" / "raw" / "memorandums"
INPUT_CSV = BASE_DIR / "data" / "interim" / "flood_memorandum_extracted_text.csv"
OUTPUT_CSV = BASE_DIR / "data" / "interim" / "flood_memorandum_ocr_results.csv"

POPPLER_PATH = r"C:\Users\hp\Downloads\Release-26.09.0-0\poppler-26.09.0\Library\bin"
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

df = pd.read_csv(INPUT_CSV).fillna({"text": ""})
df["text_length"] = pd.to_numeric(df["text_length"], errors="coerce").fillna(0)

# Only process pages with no extractable text.
empty_pages = df[
    (df["text_length"] == 0) | (df["text"].astype(str).str.strip() == "")
]

print(f"Total pages in original CSV: {len(df)}")
print(f"Pages selected for OCR: {len(empty_pages)}")

results = []
total = len(empty_pages)

for count, (_, row) in enumerate(empty_pages.iterrows(), start=1):
    filename = str(row["source_file"])
    page_number = int(row["page_number"])
    pdf_path = PDF_DIR / filename

    result = {
        "source_file": filename,
        "page_number": page_number,
        "ocr_text": "",
        "ocr_text_length": 0,
        "status": "pending",
        "error": ""
    }

    try:
        if not pdf_path.exists():
            raise FileNotFoundError(f"PDF not found: {pdf_path}")

        images = convert_from_path(
            str(pdf_path),
            first_page=page_number,
            last_page=page_number,
            dpi=200,
            poppler_path=POPPLER_PATH
        )

        text = pytesseract.image_to_string(images[0], lang="eng").strip()
        result["ocr_text"] = text
        result["ocr_text_length"] = len(text)
        result["status"] = "ok" if text else "no_text_detected"

    except Exception as exc:
        result["status"] = "error"
        result["error"] = str(exc)

    results.append(result)

    # Save incrementally so progress is not lost if interrupted.
    pd.DataFrame(results).to_csv(OUTPUT_CSV, index=False, encoding="utf-8-sig")

    if count % 10 == 0 or count == total:
        print(f"Processed {count}/{total} pages")

print("\nOCR processing finished.")
print(f"Results saved to: {OUTPUT_CSV}")

if results:
    summary = pd.DataFrame(results)["status"].value_counts()
    print("\nStatus summary:")
    print(summary.to_string())
