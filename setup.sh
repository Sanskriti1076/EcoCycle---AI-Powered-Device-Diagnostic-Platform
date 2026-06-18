#!/bin/bash

echo "Setting up Circular Economy Platform..."

# Create project structure
mkdir -p circular-economy-platform
cd circular-economy-platform
mkdir -p backend/uploads
mkdir -p frontend/static/{css,js,images}
mkdir -p ml_model

# Copy dataset
cp ../dataset.csv .

# Install Python dependencies
echo "Installing Python dependencies..."
cd backend
pip install -r requirements.txt

# Initialize database
echo "Initializing database..."
python database.py

# Train ML model
echo "Training ML model..."
cd ../ml_model
python train_model.py

# Start the application
echo "Starting the application..."
echo ""
echo "========================================="
echo "EcoCycle Platform Setup Complete!"
echo "========================================="
echo ""
echo "To start the application:"
echo "1. Open a terminal and navigate to backend/"
echo "2. Run: python app.py"
echo ""
echo "Then open frontend/index.html in your browser"
echo ""
echo "Default access:"
echo "- Backend API: http://localhost:5000"
echo "- Frontend: Open frontend/index.html"
echo "========================================="