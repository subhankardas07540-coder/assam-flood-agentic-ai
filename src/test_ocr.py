from pathlib import Path
from pdf2image import convert_from_path
import pytesseract

pdf_path = Path("data/raw/memorandums/assam_flood_memorandum_2016.pdf")
poppler_path = r"C:\Users\hp\Downloads\Release-26.09.0-0\poppler-26.09.0\Library\bin"
tesseract_path = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

pytesseract.pytesseract.tesseract_cmd = tesseract_path

if not pdf_path.exists():
    raise FileNotFoundError(f"PDF not found: {pdf_path}")

print("Converting page 1 to an image...")
images = convert_from_path(
    str(pdf_path),
    first_page=1,
    last_page=1,
    dpi=200,
    poppler_path=poppler_path
)

print("Running OCR...")
text = pytesseract.image_to_string(images[0], lang="eng")

output_path = Path("data/interim/ocr_test_2016_page1.txt")
output_path.parent.mkdir(parents=True, exist_ok=True)
output_path.write_text(text, encoding="utf-8")

print(f"\nOCR characters extracted: {len(text.strip())}")
print(f"Saved test output to: {output_path}")
print("\n--- First 1500 characters ---\n")
print(text[:1500] if text.strip() else "No text detected. The page may be blank or difficult to read.")
