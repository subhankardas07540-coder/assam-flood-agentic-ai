
import joblib
import pandas as pd
from pathlib import Path

# Load the already-trained model
model_path = Path("models/historical_impact_classifier.joblib")

print("=" * 55)
print(" ASSAM FLOOD IMPACT CLASSIFICATION - MODEL TEST")
print("=" * 55)

if not model_path.exists():
    print("ERROR: Trained model file not found!")
    raise SystemExit(1)

model = joblib.load(model_path)

# Sample test data
test_data = pd.DataFrame([
    {"year": 2025, "districts_affected": 5, "deaths": 2},
    {"year": 2025, "districts_affected": 20, "deaths": 15},
    {"year": 2025, "districts_affected": 30, "deaths": 50},
])

print("\nINPUT DATA:")
print(test_data.to_string(index=False))

# Predict impact categories
predictions = model.predict(test_data)

print("\nMODEL PREDICTIONS:")
for i, prediction in enumerate(predictions, start=1):
    print(f"Test Case {i}: {prediction}")

print("\n" + "=" * 55)
print(" CLASSIFICATION TEST COMPLETED")
print("=" * 55)
