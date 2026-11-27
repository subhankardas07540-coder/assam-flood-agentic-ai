from pathlib import Path
import pandas as pd

base = Path(__file__).resolve().parent.parent
csv_path = base / "data" / "interim" / "flood_page_review_sample.csv"

df = pd.read_csv(csv_path).fillna("")

# Start with the first three selected pages from 2015.
sample = df[df["source_file"].str.contains("2015", na=False)].head(3)

for _, row in sample.iterrows():
    print("\n" + "=" * 80)
    print("FILE:", row["source_file"])
    print("PAGE:", row["page_number"])
    print("CATEGORIES:", row["categories"])
    print("=" * 80)
    print(str(row["combined_text"])[:3500])

