from pathlib import Path
import csv
from pypdf import PdfReader

PROJECT_DIR = Path(__file__).resolve().parent.parent
PDF_DIR = PROJECT_DIR / "data" / "raw" / "memorandums"
OUTPUT_DIR = PROJECT_DIR / "data" / "interim"
OUTPUT_FILE = OUTPUT_DIR / "flood_memorandum_extracted_text.csv"


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    pdf_files = sorted(PDF_DIR.glob("*.pdf"))

    if not pdf_files:
        print(f"No PDFs found in: {PDF_DIR}")
        return

    total_pages = 0
    empty_pages = 0

    with OUTPUT_FILE.open("w", newline="", encoding="utf-8-sig") as csv_file:
        writer = csv.DictWriter(
            csv_file,
            fieldnames=["source_file", "page_number", "text", "text_length"],
        )
        writer.writeheader()

        for pdf_path in pdf_files:
            print(f"Reading: {pdf_path.name}")
            try:
                reader = PdfReader(str(pdf_path))
                for page_number, page in enumerate(reader.pages, start=1):
                    try:
                        page_text = (page.extract_text() or "").strip()
                    except Exception as error:
                        print(f"  Page {page_number} error: {error}")
                        page_text = ""

                    writer.writerow({
                        "source_file": pdf_path.name,
                        "page_number": page_number,
                        "text": page_text,
                        "text_length": len(page_text),
                    })
                    total_pages += 1
                    if not page_text:
                        empty_pages += 1
            except Exception as error:
                print(f"  PDF error: {error}")

    print("\nExtraction finished.")
    print(f"PDFs found: {len(pdf_files)}")
    print(f"Pages processed: {total_pages}")
    print(f"Pages with no extractable text: {empty_pages}")
    print(f"CSV saved to: {OUTPUT_FILE}")


if __name__ == "__main__":
    main()
