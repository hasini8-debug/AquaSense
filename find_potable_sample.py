
import joblib
import pandas as pd
import numpy as np
import os

artifact = joblib.load("water_quality_final_model.pkl")

model = artifact["model"]
features = artifact["features"]
threshold = artifact["threshold"]

rng = np.random.default_rng(42)

best_sample = None
best_probability = 0

for _ in range(50000):

    sample = {
        "ph": rng.uniform(6.0, 8.5),
        "Hardness": rng.uniform(100, 250),
        "Solids": rng.uniform(5000, 20000),
        "Chloramines": rng.uniform(3, 8),
        "Sulfate": rng.uniform(150, 350),
        "Conductivity": rng.uniform(200, 500),
        "Organic_carbon": rng.uniform(5, 12),
        "Trihalomethanes": rng.uniform(30, 70),
        "Turbidity": rng.uniform(1, 4)
    }

    input_df = pd.DataFrame(
        [[sample[f] for f in features]],
        columns=features
    )

    probabilities = model.predict_proba(input_df)[0]
    potable_probability = float(probabilities[1])

    if potable_probability > best_probability:
        best_probability = potable_probability
        best_sample = sample

    if potable_probability >= threshold:
        print("\nPOTABLE SAMPLE FOUND!")
        print(pd.DataFrame([sample]).to_string(index=False))
        print(f"\nPotable probability: {potable_probability * 100:.2f}%")
        break

else:
    print("\nNo sample crossed the classification threshold.")
    print("Best sample found:")
    print(pd.DataFrame([best_sample]).to_string(index=False))
    print(f"\nPotable probability: {best_probability * 100:.2f}%")
