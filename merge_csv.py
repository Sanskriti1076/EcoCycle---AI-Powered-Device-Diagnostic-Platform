import pandas as pd
import os

BASE_DIR = r"C:\Users\ilove\OneDrive\Desktop\New folder (4)"

flipkart = pd.read_csv(os.path.join(BASE_DIR, "data", "flipkart_dataset.csv"))
food = pd.read_csv(os.path.join(BASE_DIR, "data", "food_dataset.csv"))

final = pd.concat([flipkart, food], ignore_index=True)

out = os.path.join(BASE_DIR, "data", "dataset.csv")
final.to_csv(out, index=False)

print("🎉 FINAL DATASET READY")
print("Total rows:", len(final))
print("Saved at:", out)
