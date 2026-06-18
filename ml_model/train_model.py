import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestRegressor
from sklearn.preprocessing import LabelEncoder, StandardScaler
from sklearn.metrics import mean_squared_error, r2_score
import joblib
import matplotlib.pyplot as plt
import seaborn as sns

# Load and preprocess dataset
def load_and_preprocess_data(filepath):
    df = pd.read_csv(filepath)
    
    print(f"Dataset loaded: {len(df)} rows")
    print(f"Columns: {df.columns.tolist()}")
    
    # Create features
    df['description_length'] = df['description'].apply(lambda x: len(str(x)))
    
    # Handle missing values
    df['brand'] = df['brand'].fillna('Unknown')
    df['price'] = pd.to_numeric(df['price'], errors='coerce')
    df['price'] = df['price'].fillna(df['price'].median())
    
    # Create price range encoding
    price_range_map = {'Low': 1, 'Medium': 2, 'High': 3}
    df['price_range_encoded'] = df['price_range'].map(price_range_map)
    
    # Extract main category from nested category
    df['main_category'] = df['category'].apply(
        lambda x: str(x).split('>>')[0].strip() if '>>' in str(x) else str(x).strip()
    )
    
    return df

def train_price_prediction_model(df):
    # Prepare features
    features = ['price_range_encoded', 'description_length']
    
    # Encode categorical features
    categorical_features = ['main_category', 'brand']
    encoders = {}
    
    for feature in categorical_features:
        le = LabelEncoder()
        df[f'{feature}_encoded'] = le.fit_transform(df[feature].astype(str))
        features.append(f'{feature}_encoded')
        encoders[feature] = le
    
    X = df[features]
    y = df['price']
    
    # Split data
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42
    )
    
    # Scale features
    scaler = StandardScaler()
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Train model
    model = RandomForestRegressor(
        n_estimators=200,
        max_depth=20,
        min_samples_split=5,
        min_samples_leaf=2,
        random_state=42
    )
    
    model.fit(X_train_scaled, y_train)
    
    # Evaluate
    y_pred = model.predict(X_test_scaled)
    mse = mean_squared_error(y_test, y_pred)
    r2 = r2_score(y_test, y_pred)
    
    print(f"Model Performance:")
    print(f"MSE: {mse:.2f}")
    print(f"R² Score: {r2:.3f}")
    print(f"Feature importance:")
    
    feature_importance = pd.DataFrame({
        'feature': features,
        'importance': model.feature_importances_
    }).sort_values('importance', ascending=False)
    
    print(feature_importance)
    
    # Save model
    model_data = {
        'model': model,
        'scaler': scaler,
        'encoders': encoders,
        'features': features
    }
    
    joblib.dump(model_data, 'price_prediction_model.pkl')
    print("Model saved as 'price_prediction_model.pkl'")
    
    # Plot feature importance
    plt.figure(figsize=(10, 6))
    sns.barplot(x='importance', y='feature', data=feature_importance)
    plt.title('Feature Importance for Price Prediction')
    plt.tight_layout()
    plt.savefig('feature_importance.png')
    
    return model, scaler, encoders

def main():
    print("Training price prediction model...")
    
    # Load data
    df = load_and_preprocess_data(r'C:\Users\ilove\OneDrive\Desktop\New folder (4)\data\dataset.csv')
    
    # Train model
    model, scaler, encoders = train_price_prediction_model(df)
    
    # Test prediction
    test_features = {
        'main_category': 'Clothing',
        'brand': 'Alisha',
        'price_range': 'Low',
        'description_length': 50
    }
    
    # Prepare test input
    test_df = pd.DataFrame([test_features])
    
    for feature in ['main_category', 'brand']:
        if feature in encoders:
            try:
                test_df[f'{feature}_encoded'] = encoders[feature].transform(
                    test_df[feature].astype(str)
                )
            except:
                test_df[f'{feature}_encoded'] = 0
    
    price_range_map = {'Low': 1, 'Medium': 2, 'High': 3}
    test_df['price_range_encoded'] = test_df['price_range'].map(price_range_map)
    
    features_used = ['price_range_encoded', 'description_length', 
                     'main_category_encoded', 'brand_encoded']
    
    X_test = test_df[features_used]
    X_test_scaled = scaler.transform(X_test)
    
    predicted_price = model.predict(X_test_scaled)[0]
    print(f"\nTest prediction for {test_features}:")
    print(f"Predicted price: ₹{predicted_price:.2f}")

if __name__ == '__main__':
    main()