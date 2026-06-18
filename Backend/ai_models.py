import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder, StandardScaler
import joblib
import os
from PIL import Image
import easyocr
import re
import nltk
from nltk.corpus import stopwords
import cv2

# Download NLTK data
nltk.download('stopwords')
nltk.download('punkt')

class PricePredictor:
    def __init__(self, model_path='ml_model/price_model.pkl'):
        self.model = None
        self.label_encoders = {}
        self.scaler = StandardScaler()
        self.model_path = model_path
        
        if os.path.exists(model_path):
            self.load_model()
        else:
            self.train_model()
    
    def preprocess_data(self, df):
        # Create copy to avoid warnings
        df = df.copy()
        
        # Fill missing values
        df['brand'].fillna('Unknown', inplace=True)
        df['price'].fillna(df['price'].median(), inplace=True)
        
        # Extract features from description
        df['description_length'] = df['description'].apply(lambda x: len(str(x)))
        df['has_brand'] = df['brand'].apply(lambda x: 0 if x == 'Unknown' else 1)
        
        # Encode categorical variables
        categorical_cols = ['category', 'brand']
        for col in categorical_cols:
            le = LabelEncoder()
            df[col] = le.fit_transform(df[col].astype(str))
            self.label_encoders[col] = le
        
        return df
    
    def train_model(self):
        # Load dataset
        df = pd.read_csv('dataset.csv')
        
        # Preprocess
        df_processed = self.preprocess_data(df)
        
        # Prepare features and target
        features = ['category', 'brand', 'price']  # Using price as original_price
        X = df_processed[features]
        y = df_processed['price']  # Using same price as target for demonstration
        
        # Split data
        X_train, X_test, y_train, y_test = train_test_split(
            X, y, test_size=0.2, random_state=42
        )
        
        # Scale features
        X_train_scaled = self.scaler.fit_transform(X_train)
        X_test_scaled = self.scaler.transform(X_test)
        
        # Train model
        self.model = RandomForestRegressor(n_estimators=100, random_state=42)
        self.model.fit(X_train_scaled, y_train)
        
        # Save model
        os.makedirs('ml_model', exist_ok=True)
        joblib.dump({
            'model': self.model,
            'label_encoders': self.label_encoders,
            'scaler': self.scaler
        }, self.model_path)
        
        print(f"Model trained and saved. Test R²: {self.model.score(X_test_scaled, y_test):.3f}")
    
    def load_model(self):
        saved_data = joblib.load(self.model_path)
        self.model = saved_data['model']
        self.label_encoders = saved_data['label_encoders']
        self.scaler = saved_data['scaler']
    
    def predict(self, features):
        if not self.model:
            self.load_model()
        
        # Prepare input features
        input_data = pd.DataFrame([{
            'category': features.get('category', 'Other'),
            'brand': features.get('brand', 'Unknown'),
            'price': features.get('original_price', 0)
        }])
        
        # Encode categorical variables
        for col in ['category', 'brand']:
            if col in self.label_encoders:
                try:
                    input_data[col] = self.label_encoders[col].transform(
                        input_data[col].astype(str)
                    )
                except:
                    input_data[col] = 0
        
        # Scale features
        input_scaled = self.scaler.transform(input_data[['category', 'brand', 'price']])
        
        # Make prediction
        prediction = self.model.predict(input_scaled)[0]
        
        # Adjust based on condition
        condition_multiplier = {
            'new': 0.8,
            'like new': 0.7,
            'good': 0.5,
            'fair': 0.3,
            'poor': 0.1,
            'used': 0.4,
            'refurbished': 0.6,
            'damaged': 0.2
        }
        
        condition = features.get('condition', 'used').lower()
        multiplier = condition_multiplier.get(condition, 0.4)
        
        # Adjust based on description length (more details might indicate better quality)
        description_length = len(features.get('description', ''))
        if description_length > 100:
            multiplier *= 1.1
        elif description_length < 20:
            multiplier *= 0.9
        
        suggested_price = prediction * multiplier
        
        # Ensure price is reasonable
        original_price = features.get('original_price', 0)
        if original_price > 0:
            suggested_price = min(suggested_price, original_price * 0.8)
        
        return max(10, round(suggested_price, 2))  # Minimum ₹10

class ProductClassifier:
    def __init__(self):
        self.categories = [
            'Clothing', 'Footwear', 'Electronics', 'Furniture', 
            'Books', 'Home Decor', 'Sports', 'Beauty', 
            'Automotive', 'Tools', 'Pet Supplies', 'Baby Care',
            'Jewelry', 'Watches', 'Musical Instruments', 'Office Supplies'
        ]
        
        # Keywords for classification
        self.category_keywords = {
            'Clothing': ['shirt', 'pant', 'dress', 'kurta', 'jeans', 'top', 'jacket'],
            'Footwear': ['shoe', 'boot', 'sandal', 'slipper', 'heels'],
            'Electronics': ['phone', 'laptop', 'charger', 'camera', 'tv', 'speaker'],
            'Furniture': ['sofa', 'bed', 'table', 'chair', 'wardrobe'],
            'Books': ['book', 'novel', 'textbook', 'magazine'],
            'Home Decor': ['curtain', 'carpet', 'lamp', 'showpiece', 'clock'],
            'Sports': ['cricket', 'football', 'bat', 'racket', 'gym'],
            'Beauty': ['makeup', 'cream', 'shampoo', 'perfume', 'cosmetic'],
            'Automotive': ['car', 'bike', 'tyre', 'accessory', 'spare'],
            'Tools': ['hammer', 'screwdriver', 'drill', 'wrench'],
            'Pet Supplies': ['pet', 'dog', 'cat', 'food', 'toy', 'shampoo'],
            'Baby Care': ['baby', 'diaper', 'stroller', 'toy', 'clothes'],
            'Jewelry': ['necklace', 'ring', 'bracelet', 'earring'],
            'Watches': ['watch', 'wristwatch', 'digital', 'analog'],
            'Musical Instruments': ['guitar', 'piano', 'violin', 'drum'],
            'Office Supplies': ['pen', 'notebook', 'file', 'printer']
        }
    
    def classify(self, text):
        text = text.lower()
        scores = {}
        
        for category, keywords in self.category_keywords.items():
            score = sum(1 for keyword in keywords if keyword in text)
            scores[category] = score
        
        # Return best matching category
        best_category = max(scores, key=scores.get)
        return best_category if scores[best_category] > 0 else 'Other'

def extract_text_from_image(image_path):
    """Extract text from image using EasyOCR"""
    try:
        reader = easyocr.Reader(['en'])
        result = reader.readtext(image_path, detail=0)
        return ' '.join(result)
    except:
        return ""

def extract_brand_from_text(text):
    """Extract brand names from text"""
    # Common brands in the dataset
    known_brands = [
        'Alisha', 'FabHomeDecor', 'AW', 'Sicons', 'Eternal Gandhi',
        'dilli bazaaar', 'Ladela', 'Carrel', 'Freelance', 'Style Foot',
        'Roadster', 'Libas', 'Wrangler', 'Titan', 'Lee', 'Samsung',
        'Apple', 'Nike', 'Adidas', 'Puma', 'Reebok'
    ]
    
    text_upper = text.upper()
    for brand in known_brands:
        if brand.upper() in text_upper:
            return brand
    
    return ""

def extract_price_from_text(text):
    """Extract price information from text"""
    # Look for price patterns like ₹1000, Rs. 500, 1000 INR
    price_patterns = [
        r'₹\s*(\d+(?:,\d+)*(?:\.\d+)?)',
        r'Rs\.?\s*(\d+(?:,\d+)*(?:\.\d+)?)',
        r'INR\s*(\d+(?:,\d+)*(?:\.\d+)?)',
        r'(\d+(?:,\d+)*(?:\.\d+)?)\s*(?:₹|Rs|INR)'
    ]
    
    for pattern in price_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            # Take the first match and clean it
            price_str = matches[0].replace(',', '')
            try:
                return float(price_str)
            except:
                pass
    
    return 0

def extract_details_from_image(image_path):
    """Extract product details from image"""
    text = extract_text_from_image(image_path)
    
    classifier = ProductClassifier()
    category = classifier.classify(text)
    brand = extract_brand_from_text(text)
    price = extract_price_from_text(text)
    
    return {
        'category': category,
        'brand': brand,
        'description': text[:200] + "..." if len(text) > 200 else text,
        'extracted_price': price
    }