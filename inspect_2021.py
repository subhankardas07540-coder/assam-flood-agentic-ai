import fitz

path = "data/raw/memorandums/assam_flood_memorandum_2021.pdf"
doc = fitz.open(path)

print("PDF pages:", len(doc))

for page_no, page in enumerate(doc, start=1):
    lines = page.get_text().splitlines()

    for i, line in enumerate(lines):
        if "kamrup" in line.lower() or "metropolitan" in line.lower():
            start = max(0, i - 2)
            end = min(len(lines), i + 3)
            print(f"Page {page_no}: " + " | ".join(lines[start:end]))
