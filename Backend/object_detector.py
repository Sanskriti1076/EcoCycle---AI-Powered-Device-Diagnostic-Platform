import torch
import torchvision
from torchvision import transforms
from PIL import Image
import numpy as np
import cv2

class ObjectDetector:
    def __init__(self):
        self.model = None
        self.transform = transforms.Compose([transforms.ToTensor()])
        self.coco_labels = [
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
        self.category_mapping = {
            # Food
            'cake': 'Food', 'donut': 'Food', 'pizza': 'Food', 'sandwich': 'Food',
            'hot dog': 'Food', 'apple': 'Food', 'banana': 'Food', 'orange': 'Food',
            'broccoli': 'Food', 'carrot': 'Food', 
            
            # Electronics
            'tv': 'Electronics', 'laptop': 'Electronics', 'cell phone': 'Electronics',
            'mouse': 'Electronics', 'remote': 'Electronics', 'keyboard': 'Electronics',
            'microwave': 'Electronics', 'oven': 'Electronics', 'toaster': 'Electronics',
            
            # Furniture
            'chair': 'Furniture', 'couch': 'Furniture', 'bed': 'Furniture',
            'dining table': 'Furniture', 'toilet': 'Furniture',
            
            # Home Decor
            'potted plant': 'Home Decor', 'vase': 'Home Decor', 'clock': 'Home Decor',
            
            # Books
            'book': 'Books',
            
            # Sports
            'sports ball': 'Sports', 'tennis racket': 'Sports',
            
            # Clothing/Accessories
            'handbag': 'Clothing', 'tie': 'Clothing', 'suitcase': 'Clothing',
            'backpack': 'Clothing', 'umbrella': 'Clothing',
            
            # Kitchen
            'bottle': 'Home Decor', 'wine glass': 'Home Decor', 'cup': 'Home Decor',
            'fork': 'Home Decor', 'knife': 'Home Decor', 'spoon': 'Home Decor', 'bowl': 'Home Decor',
            
            # Footwear (custom addition)
            'shoe': 'Footwear', 'sneaker': 'Footwear', 'boot': 'Footwear',
        }
        
        # Map to common product names
        self.product_name_mapping = {
            'cake': 'Cake', 'donut': 'Donut', 'pizza': 'Pizza', 'sandwich': 'Sandwich',
            'hot dog': 'Hot Dog', 'apple': 'Apple', 'banana': 'Banana', 'orange': 'Orange',
            'tv': 'Television', 'laptop': 'Laptop', 'cell phone': 'Mobile Phone',
            'book': 'Book', 'chair': 'Chair', 'bed': 'Bed', 'vase': 'Vase',
            'clock': 'Clock', 'bottle': 'Bottle', 'cup': 'Cup', 'shoe': 'Shoes'
        }
        
        self.load_model()
    
    def load_model(self):
        """Load pre-trained object detection model"""
        try:
            print("Loading object detection model...")
            self.model = torchvision.models.detection.fasterrcnn_resnet50_fpn(pretrained=True)
            self.model.eval()
            print("✓ Object detection model loaded successfully")
            return True
        except Exception as e:
            print(f"✗ Failed to load object detection model: {e}")
            return False
    
    def detect_objects(self, image_path):
        """Detect objects in an image"""
        if self.model is None:
            return {'success': False, 'error': 'Model not loaded'}
        
        try:
            # Load image
            image = Image.open(image_path).convert('RGB')
            image_tensor = self.transform(image)
            
            # Detect objects
            with torch.no_grad():
                predictions = self.model([image_tensor])
            
            # Process predictions
            boxes = predictions[0]['boxes']
            labels = predictions[0]['labels']
            scores = predictions[0]['scores']
            
            detected_objects = []
            for i in range(len(scores)):
                if scores[i] > 0.5:  # Confidence threshold
                    label_idx = labels[i].item()
                    if label_idx < len(self.coco_labels):
                        obj_name = self.coco_labels[label_idx]
                        detected_objects.append({
                            'object': obj_name,
                            'confidence': float(scores[i]),
                            'category': self.category_mapping.get(obj_name, 'Other')
                        })
            
            # Sort by confidence
            detected_objects.sort(key=lambda x: x['confidence'], reverse=True)
            
            # Get unique objects (remove duplicates)
            unique_objects = []
            seen = set()
            for obj in detected_objects:
                if obj['object'] not in seen:
                    seen.add(obj['object'])
                    unique_objects.append(obj)
            
            # Determine primary object and category
            primary_object = None
            primary_category = 'Other'
            
            if unique_objects:
                primary_object = unique_objects[0]
                primary_category = primary_object['category']
                
                # If primary is 'Other', try to find a better category
                if primary_category == 'Other':
                    for obj in unique_objects[1:]:
                        if obj['category'] != 'Other':
                            primary_category = obj['category']
                            primary_object = obj
                            break
            
            return {
                'success': True,
                'detected_objects': unique_objects[:5],  # Top 5 objects
                'primary_object': primary_object,
                'primary_category': primary_category,
                'product_name': self.product_name_mapping.get(
                    primary_object['object'] if primary_object else '', 
                    'Product'
                )
            }
            
        except Exception as e:
            return {'success': False, 'error': str(e)}
    
    def get_suggested_condition(self, object_type):
        """Suggest condition based on object type"""
        # Food items are usually fresh
        food_items = ['cake', 'donut', 'pizza', 'sandwich', 'apple', 'banana', 'orange']
        if object_type in food_items:
            return 'fresh'
        
        # Electronics are usually used
        electronics = ['tv', 'laptop', 'cell phone', 'mouse', 'keyboard']
        if object_type in electronics:
            return 'used'
        
        # Default
        return 'good'