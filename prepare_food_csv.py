import os
import pandas as pd

BASE_DIR = r"C:\Users\ilove\OneDrive\Desktop\New folder (4)"
FOOD_DIR = os.path.join(BASE_DIR, "data", "food")

PRICE_MAP = {
    "Bread": 40,
    "Dairy_product": 60,
    "Dessert": 150,
    "Egg": 10,
    "Fried_food": 120,
    "Meat": 250,
    "Noodles_Pasta": 90,
    "Rice": 70,
    "Seafood": 300,
    "Soup": 80,
    "Vegetable_Fruit": 50
}

rows = []

for category in os.listdir(FOOD_DIR):
    cat_path = os.path.join(FOOD_DIR, category)
    if not os.path.isdir(cat_path):
        continue

    for img in os.listdir(cat_path):
        img_path = os.path.join(cat_path, img)
        price = PRICE_MAP.get(category, 100)

        rows.append({
            "image_path": img_path,
            "description": f"{category} food item",
            "category": "Food",
            "brand": "Generic",
            "price": price,
            "price_range": "Low" if price < 500 else "Medium"
        })

out = os.path.join(BASE_DIR, "data", "food_dataset.csv")
pd.DataFrame(rows).to_csv(out, index=False)

print("✅ Food CSV created:", out)
