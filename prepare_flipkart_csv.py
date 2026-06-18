import pandas as pd
import os

BASE_DIR = r"C:\Users\ilove\OneDrive\Desktop\New folder (4)"
CSV_PATH = os.path.join(BASE_DIR, "flipkart_com-ecommerce_sample.csv")
OUT_DIR = os.path.join(BASE_DIR, "data")

os.makedirs(OUT_DIR, exist_ok=True)

df = pd.read_csv(CSV_PATH)

# ---- CHECK REQUIRED COLUMNS ----
print("Available columns:", df.columns.tolist())

def price_range(p):
    if p < 500:
        return "Low"
    elif p < 2000:
        return "Medium"
    else:
        return "High"

rows = []

for _, r in df.iterrows():

    # Flipkart dataset uses discounted_price or retail_price
    price = r.get("discounted_price", r.get("retail_price", None))

    if pd.isna(price):
        continue

    rows.append({
        "image_path": "",  # image will be linked later
        "description": r.get("product_name", ""),
        "category": r.get("product_category_tree", ""),
        "brand": r.get("brand", "Generic"),
        "price": price,
        "price_range": price_range(price)
    })

out_csv = os.path.join(OUT_DIR, "flipkart_dataset.csv")
pd.DataFrame(rows).to_csv(out_csv, index=False)

print("✅ Flipkart CSV CREATED SUCCESSFULLY")
print("Saved at:", out_csv)
print("Total rows:", len(rows))
