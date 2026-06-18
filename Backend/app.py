from flask import Flask, request, jsonify, send_from_directory,Response
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
import os
from datetime import datetime
from werkzeug.utils import secure_filename
import uuid
import json
import re
from PIL import Image
import io
import sys
# Add these imports at the top with your existing imports
import sys
import os
import threading
import queue
import warnings
warnings.filterwarnings('ignore', category=UserWarning)
import os
os.environ['TK_SILENCE_DEPRECATION'] = '1'
# Add path to diagnostic tool
DIAGNOSTIC_PATH = r'C:\Users\ilove\OneDrive\Desktop\fin'
if DIAGNOSTIC_PATH not in sys.path:
    sys.path.append(DIAGNOSTIC_PATH)
    print(f"✓ Added diagnostic path: {DIAGNOSTIC_PATH}")

# Try to import diagnostic modules
try:
    from laptop_diagnostic import LaptopDiagnostic
    from phone_diagnostic import PhoneDiagnostic
    DIAGNOSTIC_AVAILABLE = True
    print("✓ Device Diagnostic tools loaded successfully")
except ImportError as e:
    DIAGNOSTIC_AVAILABLE = False
    print(f"⚠️ Device Diagnostic tools not available: {e}")
# Conditional imports for AI features
try:
    import easyocr
    from geopy.geocoders import Nominatim
    from geopy.distance import geodesic
    EASYOCR_AVAILABLE = True
except ImportError:
    EASYOCR_AVAILABLE = False
    print("Warning: easyocr or geopy not installed. AI features will be limited.")

# Object Detection imports
try:
    import torch
    import torchvision
    from torchvision import transforms
    OBJECT_DETECTION_AVAILABLE = True
except ImportError:
    OBJECT_DETECTION_AVAILABLE = False
    print("Warning: PyTorch not installed. Object detection features will be limited.")

# Price Prediction Model imports
try:
    import joblib
    import pandas as pd
    import numpy as np
    PRICE_MODEL_AVAILABLE = True
except ImportError:
    PRICE_MODEL_AVAILABLE = False
    print("Warning: joblib/pandas not installed. Price prediction model features will be limited.")

app = Flask(__name__)
CORS(app)

# Configuration
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///circular_economy.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

# Initialize extensions
db = SQLAlchemy(app)

# Initialize AI components lazily
ocr_reader = None
object_detector_model = None
price_model_data = None

def get_ocr_reader():
    global ocr_reader
    if ocr_reader is None and EASYOCR_AVAILABLE:
        ocr_reader = easyocr.Reader(['en'])
    return ocr_reader

def get_object_detector():
    global object_detector_model
    if object_detector_model is None and OBJECT_DETECTION_AVAILABLE:
        try:
            object_detector_model = torchvision.models.detection.fasterrcnn_resnet50_fpn(pretrained=True)
            object_detector_model.eval()
        except Exception as e:
            print(f"Error loading object detection model: {e}")
    return object_detector_model

def get_price_model():
    global price_model_data
    if price_model_data is None and PRICE_MODEL_AVAILABLE:
        try:
            price_model_data = joblib.load('price_prediction_model.pkl')
        except:
            print("Price prediction model not found")
    return price_model_data

def get_geolocator():
    try:
        from geopy.geocoders import Nominatim
        return Nominatim(user_agent="circular_economy")
    except:
        return None

# Ensure upload directory exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Models
class User(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(100), unique=True, nullable=False)
    phone = db.Column(db.String(15), nullable=False)
    location = db.Column(db.String(200), nullable=False)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Product(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    user_id = db.Column(db.String(36), db.ForeignKey('user.id'), nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(100), nullable=False)
    brand = db.Column(db.String(100))
    original_price = db.Column(db.Float, nullable=False)
    current_price = db.Column(db.Float, nullable=False)
    ai_suggested_price = db.Column(db.Float)
    condition = db.Column(db.String(50), nullable=False)
    images = db.Column(db.JSON)
    location = db.Column(db.String(200), nullable=False)
    latitude = db.Column(db.Float)
    longitude = db.Column(db.Float)
    status = db.Column(db.String(20), default='available')
    listing_type = db.Column(db.String(20), default='sell')
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    user = db.relationship('User', backref=db.backref('products', lazy=True))

# Helper functions to replace marshmallow
def user_to_dict(user):
    """Convert User object to dictionary"""
    if not user:
        return None
    return {
        'id': user.id,
        'name': user.name,
        'email': user.email,
        'phone': user.phone,
        'location': user.location,
        'latitude': user.latitude,
        'longitude': user.longitude,
        'created_at': user.created_at.isoformat() if user.created_at else None
    }

def product_to_dict(product):
    """Convert Product object to dictionary"""
    if not product:
        return None
    
    # Get image URLs
    image_urls = []
    if product.images:
        for img in product.images:
            image_urls.append(f"/uploads/{img}")
    
    return {
        'id': product.id,
        'user_id': product.user_id,
        'title': product.title,
        'description': product.description,
        'category': product.category,
        'brand': product.brand or '',
        'original_price': product.original_price,
        'current_price': product.current_price,
        'ai_suggested_price': product.ai_suggested_price,
        'condition': product.condition,
        'images': product.images or [],
        'image_urls': image_urls,
        'location': product.location,
        'latitude': product.latitude,
        'longitude': product.longitude,
        'status': product.status,
        'listing_type': product.listing_type,
        'created_at': product.created_at.isoformat() if product.created_at else None,
        'updated_at': product.updated_at.isoformat() if product.updated_at else None,
        'user': user_to_dict(product.user) if product.user else None
    }

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def get_coordinates(location_name):
    try:
        locator = get_geolocator()
        if locator:
            location = locator.geocode(location_name)
            if location:
                return location.latitude, location.longitude
    except:
        pass
    return None, None

# ========== ENHANCED AI FUNCTIONS ==========
def detect_objects_in_image(image_path):
    """Detect objects in image using PyTorch model"""
    if not OBJECT_DETECTION_AVAILABLE:
        return {'success': False, 'detected_objects': [], 'primary_category': 'Other'}
    
    try:
        model = get_object_detector()
        if model is None:
            return {'success': False, 'detected_objects': [], 'primary_category': 'Other'}
        
        # COCO dataset labels (80 classes)
        coco_labels = [
            'person', 'bicycle', 'car', 'motorcycle', 'airplane', 'bus', 'train', 'truck',
            'boat', 'traffic light', 'fire hydrant', 'stop sign', 'parking meter', 'bench',
            'bird', 'cat', 'dog', 'horse', 'sheep', 'cow', 'elephant', 'bear', 'zebra',
            'giraffe', 'backpack', 'umbrella', 'handbag', 'tie', 'suitcase', 'frisbee',
            'skis', 'snowboard', 'sports ball', 'kite', 'baseball bat', 'baseball glove',
            'skateboard', 'surfboard', 'tennis racket', 'bottle', 'wine glass', 'cup',
            'fork', 'knife', 'spoon', 'bowl', 'banana', 'apple', 'sandwich', 'orange',
            'broccoli', 'carrot', 'hot dog', 'pizza', 'donut', 'cake', 'chair', 'couch',
            'potted plant', 'bed', 'dining table', 'toilet', 'tv', 'laptop', 'mouse',
            'remote', 'keyboard', 'cell phone', 'microwave', 'oven', 'toaster', 'sink',
            'refrigerator', 'book', 'clock', 'vase', 'scissors', 'teddy bear', 'hair drier',
            'toothbrush'
        ]
        
        # Map detected objects to our categories
        category_mapping = {
            'cake': 'Food', 'donut': 'Food', 'pizza': 'Food', 'sandwich': 'Food',
            'hot dog': 'Food', 'apple': 'Food', 'banana': 'Food', 'orange': 'Food',
            'broccoli': 'Food', 'carrot': 'Food', 'bottle': 'Food', 'wine glass': 'Food',
            'cup': 'Food', 'fork': 'Food', 'knife': 'Food', 'spoon': 'Food', 'bowl': 'Food',
            
            'tv': 'Electronics', 'laptop': 'Electronics', 'cell phone': 'Electronics',
            'mouse': 'Electronics', 'remote': 'Electronics', 'keyboard': 'Electronics',
            'microwave': 'Electronics', 'oven': 'Electronics', 'toaster': 'Electronics',
            'refrigerator': 'Electronics',
            
            'chair': 'Furniture', 'couch': 'Furniture', 'bed': 'Furniture',
            'dining table': 'Furniture', 'toilet': 'Furniture',
            
            'potted plant': 'Home Decor', 'vase': 'Home Decor', 'clock': 'Home Decor',
            
            'book': 'Books',
            
            'sports ball': 'Sports', 'tennis racket': 'Sports', 'skateboard': 'Sports',
            
            'handbag': 'Clothing', 'tie': 'Clothing', 'suitcase': 'Clothing',
            'backpack': 'Clothing', 'umbrella': 'Clothing'
        }
        
        # Load and preprocess image
        image = Image.open(image_path).convert('RGB')
        transform = transforms.Compose([transforms.ToTensor()])
        image_tensor = transform(image)
        
        # Make prediction
        with torch.no_grad():
            predictions = model([image_tensor])
        
        # Process predictions
        boxes = predictions[0]['boxes']
        labels = predictions[0]['labels']
        scores = predictions[0]['scores']
        
        detected_objects = []
        for i in range(len(scores)):
            if scores[i] > 0.5:  # Confidence threshold
                label_idx = labels[i].item()
                if label_idx < len(coco_labels):
                    obj_name = coco_labels[label_idx]
                    category = category_mapping.get(obj_name, 'Other')
                    detected_objects.append({
                        'object': obj_name,
                        'category': category,
                        'confidence': float(scores[i])
                    })
        
        # Sort by confidence
        detected_objects.sort(key=lambda x: x['confidence'], reverse=True)
        
        # Determine primary category
        primary_category = 'Other'
        if detected_objects:
            primary_category = detected_objects[0]['category']
        
        return {
            'success': True,
            'detected_objects': detected_objects[:5],  # Top 5 objects
            'primary_category': primary_category,
            'detected_items': [obj['object'] for obj in detected_objects[:3]]
        }
        
    except Exception as e:
        print(f"Object detection error: {e}")
        return {'success': False, 'detected_objects': [], 'primary_category': 'Other'}

def extract_price_from_text(text):
    """Extract price from text"""
    price_patterns = [
        r'₹\s*(\d+(?:,\d+)*(?:\.\d+)?)',
        r'Rs\.?\s*(\d+(?:,\d+)*(?:\.\d+)?)',
        r'(\d+(?:,\d+)*(?:\.\d+)?)\s*(?:₹|Rs|INR)',
        r'price\s*[:=]\s*(\d+(?:,\d+)*(?:\.\d+)?)',
        r'cost\s*[:=]\s*(\d+(?:,\d+)*(?:\.\d+)?)',
        r'mrp\s*[:=]\s*(\d+(?:,\d+)*(?:\.\d+)?)',
    ]
    
    for pattern in price_patterns:
        matches = re.findall(pattern, text, re.IGNORECASE)
        if matches:
            try:
                return float(matches[0].replace(',', ''))
            except:
                pass
    return 0

def predict_price_with_ml_model(features):
    """Predict price using trained ML model"""
    if not PRICE_MODEL_AVAILABLE:
        return 0
    
    try:
        model_data = get_price_model()
        if model_data is None:
            return 0
        
        model = model_data['model']
        scaler = model_data['scaler']
        encoders = model_data['encoders']
        
        # Prepare input
        input_data = {
            'main_category': features.get('category', 'Other'),
            'brand': features.get('brand', 'Unknown'),
            'price_range': 'Medium',
            'description_length': len(features.get('description', ''))
        }
        
        # Determine price range
        original_price = features.get('original_price', 0)
        if original_price < 500:
            input_data['price_range'] = 'Low'
        elif original_price < 5000:
            input_data['price_range'] = 'Medium'
        else:
            input_data['price_range'] = 'High'
        
        # Create DataFrame
        input_df = pd.DataFrame([input_data])
        
        # Encode categorical features
        for feature in ['main_category', 'brand']:
            if feature in encoders:
                try:
                    input_df[f'{feature}_encoded'] = encoders[feature].transform(
                        [input_data[feature]]
                    )
                except:
                    input_df[f'{feature}_encoded'] = 0
        
        # Map price range
        price_range_map = {'Low': 1, 'Medium': 2, 'High': 3}
        input_df['price_range_encoded'] = input_df['price_range'].map(price_range_map)
        
        # Get features
        features_list = model_data['features']
        for feat in features_list:
            if feat not in input_df.columns:
                input_df[feat] = 0
        
        X_input = input_df[features_list]
        X_input_scaled = scaler.transform(X_input)
        
        # Predict
        base_price = model.predict(X_input_scaled)[0]
        
        # Apply condition multiplier
        condition_multiplier = {
            'new': 0.95, 'like new': 0.8, 'good': 0.65,
            'fair': 0.5, 'poor': 0.3, 'used': 0.6,
            'refurbished': 0.75, 'damaged': 0.2,
            'fresh': 0.9, 'sealed': 0.95
        }
        
        condition = features.get('condition', 'used').lower()
        multiplier = condition_multiplier.get(condition, 0.6)
        
        return max(10, round(base_price * multiplier, 2))
        
    except Exception as e:
        print(f"ML price prediction error: {e}")
        return 0

def extract_details_from_image(image_path):
    """COMPLETE AI PIPELINE: Object Detection + OCR + Price Prediction"""
    result = {
        'success': False,
        'title': '',
        'category': 'Other',
        'brand': '',
        'description': '',
        'extracted_price': 0,
        'condition': 'used',
        'suggested_price': 0,
        'detected_objects': []
    }
    
    print("\n" + "="*60)
    print("AI PIPELINE STARTED")
    print(f"Image: {image_path}")
    print("="*60)
    
    # ===== 1. OBJECT DETECTION =====
    object_data = {'primary_category': 'Other', 'detected_items': []}
    if OBJECT_DETECTION_AVAILABLE:
        print("\n[1] Running Object Detection...")
        object_data = detect_objects_in_image(image_path)
        
        if object_data['success']:
            print(f"   ✓ Detected objects: {object_data.get('detected_items', [])}")
            print(f"   ✓ Primary category: {object_data.get('primary_category', 'Other')}")
            result['detected_objects'] = object_data.get('detected_objects', [])
        else:
            print("   ✗ Object detection failed or no objects found")
    
    # ===== 2. TEXT EXTRACTION (OCR) =====
    ocr_text = ""
    if EASYOCR_AVAILABLE:
        try:
            print("\n[2] Running OCR...")
            reader = get_ocr_reader()
            ocr_results = reader.readtext(image_path, detail=0)
            ocr_text = ' '.join(ocr_results)
            
            if ocr_text:
                print(f"   ✓ OCR extracted {len(ocr_text)} characters")
                if len(ocr_text) > 100:
                    print(f"   ✓ Sample: {ocr_text[:100]}...")
            else:
                print("   ✗ No text found in image")
        except Exception as e:
            print(f"   ✗ OCR error: {e}")
    
    # ===== 3. COMBINE RESULTS =====
    
    # Title: Use object detection or OCR
    title = ""
    
    # Try object detection first
    if object_data.get('detected_items'):
        detected_items = object_data['detected_items']
        if detected_items:
            title = detected_items[0].replace('_', ' ').title()
    
    # Fallback to OCR
    if not title and ocr_text:
        words = ocr_text.split()[:4]
        if words:
            title = ' '.join(words).title()
    
    result['title'] = title if title else "Detected Product"
    
    # Category: Prefer object detection, then OCR
    category = "Other"
    
    if object_data.get('primary_category') and object_data['primary_category'] != 'Other':
        category = object_data['primary_category']
    elif ocr_text:
        # Try to determine category from OCR text
        ocr_lower = ocr_text.lower()
        category_keywords = {
            'Food': ['cake', 'bread', 'food', 'eat', 'meal', 'snack', 'chocolate', 'sweet'],
            'Electronics': ['phone', 'mobile', 'laptop', 'tv', 'electronic', 'computer'],
            'Clothing': ['shirt', 'dress', 'jeans', 'cloth', 'wear', 'jacket'],
            'Books': ['book', 'read', 'page', 'author', 'novel'],
            'Home Decor': ['lamp', 'light', 'decor', 'home', 'vase', 'curtain'],
            'Furniture': ['chair', 'table', 'sofa', 'bed', 'furniture'],
        }
        
        for cat, keywords in category_keywords.items():
            if any(keyword in ocr_lower for keyword in keywords):
                category = cat
                break
    
    result['category'] = category
    
    # Brand: Extract from OCR
    if ocr_text:
        ocr_lower = ocr_text.lower()
        brands = ['samsung', 'apple', 'nike', 'adidas', 'sony', 'lg', 
                 'dell', 'hp', 'lenovo', 'zara', 'levis', 'puma',
                 'amul', 'nestle', 'britannia', 'cadbury', 'parle',
                 'oneplus', 'xiaomi', 'realme', 'oppo', 'vivo']
        for brand in brands:
            if brand in ocr_lower:
                result['brand'] = brand.title()
                break
    
    # Description: Combine object detection and OCR
    description_parts = []
    
    if object_data.get('detected_items'):
        items = object_data['detected_items']
        if items:
            description_parts.append(f"Contains: {', '.join(items)}")
    
    if ocr_text and len(ocr_text) > 10:
        clean_text = ' '.join(ocr_text.split()[:50])  # First 50 words
        description_parts.append(clean_text)
    
    result['description'] = '. '.join(description_parts) if description_parts else 'Product in good condition'
    
    # Condition: Suggest based on object type
    condition = 'used'
    if object_data.get('detected_items'):
        detected_items_lower = [item.lower() for item in object_data['detected_items']]
        food_items = ['cake', 'donut', 'pizza', 'sandwich', 'apple', 'banana']
        if any(food in detected_items_lower for food in food_items):
            condition = 'fresh'
        elif any(item in ['tv', 'laptop', 'phone', 'electronic'] for item in detected_items_lower):
            condition = 'used'
    
    result['condition'] = condition
    
    # Price: Extract from OCR
    if ocr_text:
        result['extracted_price'] = extract_price_from_text(ocr_text)
    
    # Suggested Price: Use ML model if available
    if result['extracted_price'] > 0:
        print("\n[3] Predicting price...")
        suggested = predict_price_with_ml_model({
            'category': result['category'],
            'brand': result['brand'],
            'original_price': result['extracted_price'],
            'condition': result['condition'],
            'description': result['description']
        })
        
        # Fallback to rule-based if ML fails
        if suggested == 0:
            suggested = predict_price_fallback({
                'original_price': result['extracted_price'],
                'condition': result['condition'],
                'category': result['category']
            })
        
        result['suggested_price'] = suggested
        print(f"   ✓ Suggested price: ₹{suggested}")
    
    result['success'] = True
    
    print("\n" + "="*60)
    print("AI RESULTS SUMMARY:")
    print(f"Title: {result['title']}")
    print(f"Category: {result['category']}")
    print(f"Brand: {result['brand']}")
    print(f"Condition: {result['condition']}")
    print(f"Extracted Price: ₹{result['extracted_price']}")
    print(f"Suggested Price: ₹{result['suggested_price']}")
    if result['detected_objects']:
        print(f"Detected: {[obj['object'] for obj in result['detected_objects'][:3]]}")
    print("="*60 + "\n")
    
    return result

def predict_price_fallback(features):
    """Fallback price prediction (rule-based)"""
    original_price = features.get('original_price', 0)
    condition = features.get('condition', 'used')
    category = features.get('category', 'Other')
    
    condition_multiplier = {
        'new': 0.8, 'like new': 0.7, 'good': 0.5,
        'fair': 0.3, 'poor': 0.2, 'used': 0.4,
        'refurbished': 0.6, 'damaged': 0.1,
        'fresh': 0.9, 'sealed': 0.95
    }
    
    category_adjustment = {
        'Electronics': 1.2, 'Clothing': 0.8, 'Furniture': 0.9,
        'Books': 0.3, 'Footwear': 0.7, 'Sports': 0.8,
        'Automotive': 1.3, 'Jewelry': 1.5, 'Watches': 1.4,
        'Food': 0.6, 'Home Decor': 0.8, 'Other': 1.0
    }
    
    base_multiplier = condition_multiplier.get(condition.lower(), 0.4)
    category_factor = category_adjustment.get(category, 1.0)
    
    suggested = original_price * base_multiplier * category_factor
    
    import random
    suggested = suggested * random.uniform(0.9, 1.1)
    
    return max(10, round(suggested, 2))

def predict_price(features):
    """Main price prediction function (uses ML model first, fallback if fails)"""
    # Try ML model first
    ml_price = predict_price_with_ml_model(features)
    if ml_price > 0:
        return ml_price
    
    # Fallback to rule-based
    return predict_price_fallback(features)

# ========== ROUTES ==========
@app.route('/api/health', methods=['GET'])
def health_check():
    return jsonify({
        "status": "healthy", 
        "ai_available": EASYOCR_AVAILABLE,
        "object_detection_available": OBJECT_DETECTION_AVAILABLE,
        "price_model_available": PRICE_MODEL_AVAILABLE
    }), 200

@app.route('/api/users', methods=['POST'])
def create_user():
    data = request.json
    latitude, longitude = get_coordinates(data.get('location', ''))
    
    user = User(
        name=data['name'],
        email=data['email'],
        phone=data['phone'],
        location=data['location'],
        latitude=latitude,
        longitude=longitude
    )
    
    db.session.add(user)
    db.session.commit()
    return jsonify(user_to_dict(user)), 201

@app.route('/api/products', methods=['POST'])
def create_product():
    try:
        data = request.form.to_dict()
        images = request.files.getlist('images')
        
        # Save images
        image_paths = []
        for image in images:
            if image and allowed_file(image.filename):
                filename = secure_filename(f"{uuid.uuid4()}_{image.filename}")
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                image.save(filepath)
                image_paths.append(filename)
        
        # Get coordinates
        latitude, longitude = get_coordinates(data.get('location', ''))
        
        # Process first image for AI analysis
        ai_details = {}
        if image_paths:
            first_image_path = os.path.join(app.config['UPLOAD_FOLDER'], image_paths[0])
            ai_details = extract_details_from_image(first_image_path)
        
        # Merge AI-extracted details with user input
        title = data.get('title') or ai_details.get('title', '')
        category = data.get('category') or ai_details.get('category', 'Other')
        brand = data.get('brand') or ai_details.get('brand', '')
        description = data.get('description') or ai_details.get('description', '')
        condition = data.get('condition') or ai_details.get('condition', 'used')
        
         # ===== FIXED: Update user info instead of creating anonymous =====
        user_email = data.get('user_email', 'unknown@example.com')
        user_name = data.get('user_name', 'Anonymous')
        user_phone = data.get('user_phone', '0000000000')
        user_location = data.get('location', 'Unknown')
        
        # Check if user exists
        user = User.query.filter_by(email=user_email).first()
        
        if user:
            # UPDATE existing user with new info
            print(f"Updating existing user {user.name} to {user_name}")
            user.name = user_name
            user.phone = user_phone
            user.location = user_location
            db.session.commit()
        else:
            # Create new user
            print(f"Creating new user: {user_name}")
            user = User(
                name=user_name,
                email=user_email,
                phone=user_phone,
                location=user_location
            )
            db.session.add(user)
            db.session.commit()
        
        # Calculate AI suggested price
        features = {
            'category': category,
            'brand': brand,
            'original_price': float(data.get('original_price', 0)),
            'condition': condition,
            'description': description
        }
        
        ai_suggested_price = predict_price(features)
        
        product = Product(
            user_id=user.id,
            title=title if title else data.get('title', 'Unnamed Product'),
            description=description,
            category=category,
            brand=brand,
            original_price=float(data.get('original_price', 0)),
            current_price=float(data.get('current_price', 0)),
            ai_suggested_price=ai_suggested_price,
            condition=condition,
            images=image_paths,
            location=data['location'],
            latitude=latitude,
            longitude=longitude,
            listing_type=data.get('listing_type', 'sell')
        )
        
        db.session.add(product)
        db.session.commit()
        
        return jsonify(product_to_dict(product)), 201
    except Exception as e:
        print(f"Error in create_product: {str(e)}")
        return jsonify({"error": str(e)}), 400

@app.route('/api/products', methods=['GET'])
def get_products():
    # Get filters
    category = request.args.get('category')
    min_price = request.args.get('min_price')
    max_price = request.args.get('max_price')
    search = request.args.get('search')
    
    query = Product.query.filter_by(status='available')
    
    if category and category != 'All':
        query = query.filter(Product.category.ilike(f'%{category}%'))
    if min_price:
        query = query.filter(Product.current_price >= float(min_price))
    if max_price:
        query = query.filter(Product.current_price <= float(max_price))
    if search:
        query = query.filter(
            (Product.title.ilike(f'%{search}%')) | 
            (Product.description.ilike(f'%{search}%'))
        )
    
    products = query.order_by(Product.created_at.desc()).all()
    
    # Use helper function to convert products
    result = [product_to_dict(p) for p in products]
    return jsonify(result), 200

@app.route('/api/products/<product_id>', methods=['GET'])
def get_product(product_id):
    product = Product.query.get(product_id)
    if not product:
        return jsonify({"error": "Product not found"}), 404
    
    return jsonify(product_to_dict(product)), 200

@app.route('/api/ai/suggest-price', methods=['POST'])
def suggest_price():
    data = request.json
    suggested_price = predict_price(data)
    return jsonify({"suggested_price": suggested_price}), 200

@app.route('/api/ai/extract-details', methods=['POST'])
def extract_details():
    if 'image' not in request.files:
        return jsonify({"error": "No image provided"}), 400
    
    image = request.files['image']
    if image and allowed_file(image.filename):
        filename = secure_filename(f"{uuid.uuid4()}_{image.filename}")
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        image.save(filepath)
        
        details = extract_details_from_image(filepath)
        
        # Clean up temp file
        try:
            os.remove(filepath)
        except:
            pass
        
        return jsonify(details), 200
    
    return jsonify({"error": "Invalid file"}), 400

@app.route('/uploads/<filename>')
def uploaded_file(filename):
    return send_from_directory(app.config['UPLOAD_FOLDER'], filename)

@app.route('/api/categories', methods=['GET'])
def get_categories():
    # Return predefined categories plus any from database - UPDATED WITH FOOD
    predefined = [
        'Clothing', 'Electronics', 'Furniture', 'Books',
        'Footwear', 'Food', 'Home Decor', 'Sports', 'Beauty',
        'Automotive', 'Tools', 'Pet Supplies', 'Baby Care',
        'Jewelry', 'Watches', 'Other'
    ]
    
    try:
        db_categories = db.session.query(Product.category).distinct().all()
        db_categories = [cat[0] for cat in db_categories if cat[0]]
        all_categories = list(set(predefined + db_categories))
    except:
        all_categories = predefined
    
    return jsonify(all_categories), 200

@app.route('/api/sample-data', methods=['GET'])
def create_sample_data():
    """Create sample products for testing"""
    try:
        # Create sample user
        user = User.query.filter_by(email='sample@example.com').first()
        if not user:
            user = User(
                name='Sample Seller',
                email='sample@example.com',
                phone='9876543210',
                location='Mumbai, Maharashtra'
            )
            db.session.add(user)
            db.session.commit()
        
        # Sample products - ADDED FOOD SAMPLE
        samples = [
            {
                'title': 'iPhone 13 Pro Max - Like New',
                'description': '256GB, Sierra Blue, 98% battery health, with original box',
                'category': 'Electronics',
                'brand': 'Apple',
                'original_price': 129999,
                'current_price': 89999,
                'condition': 'like new',
                'location': 'Mumbai, Maharashtra'
            },
            {
                'title': 'Leather Jacket - Size M',
                'description': 'Genuine leather jacket, worn only twice, perfect condition',
                'category': 'Clothing',
                'brand': 'Zara',
                'original_price': 8999,
                'current_price': 3999,
                'condition': 'good',
                'location': 'Delhi, NCR'
            },
            {
                'title': 'Chocolate Cake - Fresh',
                'description': 'Freshly baked chocolate cake, serves 8-10 people',
                'category': 'Food',
                'brand': 'Amul',
                'original_price': 1200,
                'current_price': 800,
                'condition': 'fresh',
                'location': 'Bangalore, Karnataka'
            }
        ]
        
        for sample in samples:
            product = Product(
                user_id=user.id,
                title=sample['title'],
                description=sample['description'],
                category=sample['category'],
                brand=sample['brand'],
                original_price=sample['original_price'],
                current_price=sample['current_price'],
                ai_suggested_price=sample['current_price'] * 0.9,
                condition=sample['condition'],
                images=['sample_product.jpg'],
                location=sample['location'],
                listing_type='sell'
            )
            db.session.add(product)
        
        db.session.commit()
        
        return jsonify({
            "message": f"Created {len(samples)} sample products",
            "products": [product_to_dict(p) for p in Product.query.filter_by(user_id=user.id).all()]
        }), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 400

# ========== FRONTEND SERVING ROUTES ==========
# Get the correct path to frontend (sibling directory)
current_dir = os.path.dirname(os.path.abspath(__file__))
parent_dir = os.path.dirname(current_dir)
FRONTEND_PATH = os.path.join(parent_dir, 'Frontend')

print(f"Looking for frontend at: {FRONTEND_PATH}")
if os.path.exists(FRONTEND_PATH):
    print(f"✓ Frontend folder found!")
    print(f"Files in frontend: {os.listdir(FRONTEND_PATH)}")
else:
    print(f"✗ Frontend folder not found at: {FRONTEND_PATH}")

@app.route('/')
def serve_index():
    """Serve the main index page"""
    try:
        return send_from_directory(FRONTEND_PATH, 'index.html')
    except Exception as e:
        print(f"Error serving index.html: {e}")
        return jsonify({
            "error": "Frontend not found", 
            "path": FRONTEND_PATH,
            "files": os.listdir(FRONTEND_PATH) if os.path.exists(FRONTEND_PATH) else "Directory not found"
        }), 404

@app.route('/<path:path>')
def serve_frontend(path):
    """Serve all frontend files (HTML, CSS, JS, images)"""
    # Skip API routes
    if path.startswith('api/'):
        return jsonify({"error": "API route not found"}), 404
    
    # Handle uploads
    if path.startswith('uploads/'):
        filename = path.replace('uploads/', '')
        try:
            return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
        except:
            return jsonify({"error": "File not found"}), 404
    
    # Serve static files from frontend directory
    try:
        return send_from_directory(FRONTEND_PATH, path)
    except Exception as e:
        print(f"Error serving {path}: {e}")
        # If specific file not found, try serving index.html for SPA routing
        if '.' not in path or path.endswith('/'):
            try:
                return send_from_directory(FRONTEND_PATH, 'index.html')
            except:
                return jsonify({"error": f"Frontend file not found: {path}"}), 404
        else:
            return jsonify({"error": f"File not found: {path}"}), 404

# Special routes for common frontend pages
@app.route('/list-item.html')
def serve_list_item():
    try:
        return send_from_directory(FRONTEND_PATH, 'list-item.html')
    except:
        return jsonify({"error": "list-item.html not found"}), 404

@app.route('/browse.html')
def serve_browse():
    try:
        return send_from_directory(FRONTEND_PATH, 'browse.html')
    except:
        return jsonify({"error": "browse.html not found"}), 404

@app.route('/product-details.html')
def serve_product_details():
    try:
        return send_from_directory(FRONTEND_PATH, 'product-details.html')
    except:
        return jsonify({"error": "product-details.html not found"}), 404

@app.route('/my-listings.html')
def serve_my_listings():
    try:
        return send_from_directory(FRONTEND_PATH, 'my-listings.html')
    except:
        return jsonify({"error": "my-listings.html not found"}), 404

@app.route('/profile.html')
def serve_profile():
    try:
        return send_from_directory(FRONTEND_PATH, 'profile.html')
    except:
        return jsonify({"error": "profile.html not found"}), 404

@app.route('/login.html')
def serve_login():
    try:
        return send_from_directory(FRONTEND_PATH, 'login.html')
    except:
        return jsonify({"error": "login.html not found"}), 404

@app.route('/register.html')
def serve_register():
    try:
        return send_from_directory(FRONTEND_PATH, 'register.html')
    except:
        return jsonify({"error": "register.html not found"}), 404
# ========== DEVICE DIAGNOSTIC ROUTES ==========

@app.route('/api/diagnostic/status', methods=['GET'])
def diagnostic_status():
    """Check if diagnostic tools are available"""
    return jsonify({
        'available': DIAGNOSTIC_AVAILABLE,
        'message': 'Device diagnostic tools are ready' if DIAGNOSTIC_AVAILABLE else 'Diagnostic tools not installed',
        'path': DIAGNOSTIC_PATH
    })

@app.route('/api/diagnostic/check-connection', methods=['POST'])
def check_diagnostic_connection():
    """Check if phone is connected via ADB"""
    if not DIAGNOSTIC_AVAILABLE:
        return jsonify({'error': 'Diagnostic tools not available', 'connected': False}), 503
    
    data = request.json
    phone_type = data.get('phoneType', 'android')
    
    try:
        diagnostic = PhoneDiagnostic(phone_type)
        connected = diagnostic.check_connection()
        
        return jsonify({
            'connected': connected,
            'deviceModel': diagnostic.device_model if connected else None
        })
    except Exception as e:
        print(f"Connection check error: {e}")
        return jsonify({'error': str(e), 'connected': False}), 500

@app.route('/api/diagnostic/run', methods=['POST'])
def run_diagnosis():
    """Run diagnostic tests and stream results"""
    if not DIAGNOSTIC_AVAILABLE:
        return jsonify({'error': 'Diagnostic tools not available'}), 503
    
    data = request.json
    device_type = data.get('deviceType', 'laptop')
    phone_type = data.get('phoneType', 'android')
    tests = data.get('tests', [])
    
    def generate():
        try:
            if device_type == 'laptop':
                yield "🔍 LAPTOP/PC DIAGNOSIS STARTED\n"
                yield "=" * 50 + "\n\n"
                
                diagnostic = LaptopDiagnostic()
                
                for test_name in tests:
                    yield f"\n▶ Running {test_name.upper()} test...\n"
                    yield "-" * 30 + "\n"
                    
                    try:
                        if test_name == 'processor':
                            result = diagnostic.test_processor()
                        elif test_name == 'ram':
                            result = diagnostic.test_ram()
                        elif test_name == 'storage':
                            result = diagnostic.test_storage()
                        elif test_name == 'battery':
                            result = diagnostic.test_battery()
                        elif test_name == 'display':
                            result = diagnostic.test_display()
                        elif test_name == 'keyboard':
                            result = diagnostic.test_keyboard()
                        elif test_name == 'trackpad':
                            result = diagnostic.test_trackpad()
                        elif test_name == 'usb':
                            result = diagnostic.test_usb_ports()
                        elif test_name == 'charging':
                            result = diagnostic.test_charging_port()
                        elif test_name == 'hinges':
                            result = diagnostic.test_hinges()
                        elif test_name == 'speaker':
                            result = diagnostic.test_audio_webcam()
                        elif test_name == 'system':
                            result = diagnostic.get_system_info()
                        else:
                            result = f"Test '{test_name}' not implemented"
                        
                        yield result + "\n\n"
                        
                    except Exception as e:
                        yield f"❌ Error in {test_name} test: {str(e)}\n\n"
                
                yield "\n✅ LAPTOP DIAGNOSIS COMPLETED!\n"
                
            else:  # phone
                yield "📱 PHONE DIAGNOSIS STARTED\n"
                yield "=" * 50 + "\n\n"
                
                diagnostic = PhoneDiagnostic(phone_type)
                
                # Check connection first
                yield "Checking phone connection...\n"
                if not diagnostic.check_connection():
                    yield "❌ Phone not connected. Please:\n"
                    yield "   1. Connect phone via USB\n"
                    yield "   2. Enable USB debugging\n"
                    yield "   3. Accept the debugging prompt on your phone\n"
                    return
                
                yield f"✅ Connected to: {diagnostic.device_model}\n\n"
                
                for test_name in tests:
                    yield f"\n▶ Running {test_name.upper()} test...\n"
                    yield "-" * 30 + "\n"
                    
                    try:
                        if test_name == 'processor':
                            result = diagnostic.get_processor_info()
                        elif test_name == 'ram':
                            result = diagnostic.test_ram()
                        elif test_name == 'storage':
                            result = diagnostic.test_storage()
                        elif test_name == 'os':
                            result = diagnostic.get_os_version()
                        elif test_name == 'battery':
                            result = diagnostic.test_battery()
                        elif test_name == 'display':
                            result = diagnostic.interactive_display_test()
                        elif test_name == 'camera':
                            result = diagnostic.interactive_camera_test()
                        elif test_name == 'audio':
                            result = diagnostic.interactive_audio_test()
                        elif test_name == 'network':
                            result = diagnostic.test_network_sim()
                        elif test_name == 'wifi':
                            result = diagnostic.test_wifi_bluetooth()
                        elif test_name == 'gps':
                            result = diagnostic.test_gps()
                        elif test_name == 'frp':
                            result = diagnostic.check_lock_status()
                        elif test_name == 'reset':
                            result = diagnostic.check_reset_status()
                        else:
                            result = f"Test '{test_name}' not implemented"
                        
                        yield result + "\n\n"
                        
                    except Exception as e:
                        yield f"❌ Error in {test_name} test: {str(e)}\n\n"
                
                yield "\n✅ PHONE DIAGNOSIS COMPLETED!\n"
                
        except Exception as e:
            yield f"❌ Diagnosis failed: {str(e)}\n"
    
    return Response(generate(), mimetype='text/plain')
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        
        # Initialize AI models
        print("\nInitializing AI Models...")
        if EASYOCR_AVAILABLE:
            print("✓ EasyOCR ready for text extraction")
        if OBJECT_DETECTION_AVAILABLE:
            print("✓ Object Detection ready (PyTorch)")
        if PRICE_MODEL_AVAILABLE:
            print("✓ Price Prediction Model ready")
        
        # Create sample image if it doesn't exist
        sample_image = os.path.join(app.config['UPLOAD_FOLDER'], 'sample_product.jpg')
        if not os.path.exists(sample_image):
            try:
                from PIL import Image, ImageDraw
                img = Image.new('RGB', (400, 300), color='lightgray')
                draw = ImageDraw.Draw(img)
                draw.text((100, 140), 'Product Image', fill='black')
                img.save(sample_image)
                print("Created sample product image")
            except:
                pass
    
    print("\n" + "=" * 60)
    print("EcoCycle Backend Server")
    print("=" * 60)
    print("AI CAPABILITIES:")
    print(f"  • Text Recognition (OCR): {'✓ READY' if EASYOCR_AVAILABLE else '✗ NOT AVAILABLE'}")
    print(f"  • Object Detection: {'✓ READY' if OBJECT_DETECTION_AVAILABLE else '✗ NOT AVAILABLE'}")
    print(f"  • Price Prediction: {'✓ READY' if PRICE_MODEL_AVAILABLE else '✗ NOT AVAILABLE'}")
    print(f"  • Auto-fill Forms: ✓ READY")
    print(f"\nFrontend path: {FRONTEND_PATH}")
    print("Server running on: http://localhost:5000")
    print("\nACCESS THESE URLS:")
    print("  Home page:        http://localhost:5000/")
    print("  List item page:   http://localhost:5000/list-item.html")
    print("  Browse products:  http://localhost:5000/browse.html")
    print("\nAPI Endpoints:")
    print("  GET  /api/health")
    print("  GET  /api/products")
    print("  POST /api/products")
    print("  GET  /api/categories")
    print("  POST /api/ai/suggest-price")
    print("  POST /api/ai/extract-details (UPLOAD IMAGE FOR AUTO-FILL)")
    print("  GET  /api/sample-data (for testing)")
    print("=" * 60)
    
    app.run(debug=True, port=5000, host='0.0.0.0')