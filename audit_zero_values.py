
import pandas as pd

input_file = "data/processed/district_flood_history_2015_2025.csv"
output_file = "reports/zero_value_review.csv"

df = pd.read_csv(input_file)

metrics = [
    "population_affected",
    "flood_deaths",
    "urban_flood_deaths",
    "landslide_deaths"
]

review_rows = []

for metric in metrics:
    zero_records = df[df[metric] == 0].copy()

    for _, row in zero_records.iterrows():
        review_rows.append({
            "year": row["year"],
            "district": row["district"],
            "metric": metric,
            "value": row[metric],
            "data_status": row["data_status"],
            "review_required": True
        })

review = pd.DataFrame(review_rows)

review.to_csv(output_file, index=False)

print("=" * 50)
print("ASSAM FLOOD DATA QUALITY AUDIT")
print("=" * 50)
print("Zero-value records:", len(review))
print("Records requiring source verification:", len(review))
print("Report saved to:", output_file)
print("\nZERO VALUES BY METRIC:")
print(review["metric"].value_counts().to_string())
print("\nFIRST 15 REVIEW RECORDS:")
print(review.head(15).to_string(index=False))
