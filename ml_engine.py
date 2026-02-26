import pandas as pd
import numpy as np
import os
import joblib
import math
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.compose import ColumnTransformer
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score
from data_cleaner import clean_and_merge_data

MODEL_DIR = "models"
PRICE_MODEL_PATH = os.path.join(MODEL_DIR, "price_model.pkl")
RENT_MODEL_PATH = os.path.join(MODEL_DIR, "rent_model.pkl")
PREPROCESSOR_PATH = os.path.join(MODEL_DIR, "preprocessor.pkl")
DATA_PATH = "data/real_estate_data.csv"

def get_or_create_data():
    if not os.path.exists(DATA_PATH):
        clean_and_merge_data()
    return pd.read_csv(DATA_PATH)

def train_models():
    os.makedirs(MODEL_DIR, exist_ok=True)
    df = get_or_create_data()
    
    # We no longer train on `location` string, only raw coordinates & stats
    X = df.drop(columns=["price", "rent", "location", "state"])
    y_price = df["price"]
    y_rent = df["rent"]
    
    categorical_features = ["furnishing"]
    numerical_features = [
        "latitude", "longitude", "population",
        "area_sqft", "bhk", "age_years", "floor_num", 
        "has_parking", "has_gym", "has_pool", 
        "has_power_backup", "has_security", "has_lift", "has_balcony"
    ]
    
    preprocessor = ColumnTransformer(
        transformers=[
            ("num", StandardScaler(), numerical_features),
            ("cat", OneHotEncoder(handle_unknown="ignore"), categorical_features)
        ])
    
    X_processed = preprocessor.fit_transform(X)
    joblib.dump(preprocessor, PREPROCESSOR_PATH)
    
    # Train Price Model
    print("Training Geospatial Price Regression model...")
    price_model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    price_model.fit(X_processed, y_price)
    
    price_preds = price_model.predict(X_processed)
    price_error_std = np.std(y_price - price_preds)
    price_r2 = r2_score(y_price, price_preds)
    
    joblib.dump({
        "model": price_model,
        "error_std": price_error_std,
        "accuracy": price_r2
    }, PRICE_MODEL_PATH)
    
    # Train Rent Model
    print("Training Geospatial Rent Regression model...")
    rent_model = RandomForestRegressor(n_estimators=100, random_state=42, n_jobs=-1)
    rent_model.fit(X_processed, y_rent)
    
    rent_preds = rent_model.predict(X_processed)
    rent_error_std = np.std(y_rent - rent_preds)
    rent_r2 = r2_score(y_rent, rent_preds)
    
    joblib.dump({
        "model": rent_model,
        "error_std": rent_error_std,
        "accuracy": rent_r2
    }, RENT_MODEL_PATH)
    
    print("All models trained and saved to /models")

def haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371.0 # Earth radius in km
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2)**2 + math.cos(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.sin(dlon / 2)**2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return R * c

def predict(input_data):
    """
    input_data is a dict containing features for a single property including lat, lon, pop.
    """
    if not (os.path.exists(PRICE_MODEL_PATH) and os.path.exists(RENT_MODEL_PATH)):
        train_models()
        
    df = get_or_create_data()
    
    # Drop location from input to the model (only keeping it in dictionary for display)
    model_input = input_data.copy()
    if 'location' in model_input:
        del model_input['location']
        
    input_df = pd.DataFrame([model_input])
    preprocessor = joblib.load(PREPROCESSOR_PATH)
    price_data = joblib.load(PRICE_MODEL_PATH)
    rent_data = joblib.load(RENT_MODEL_PATH)
    
    X_input = preprocessor.transform(input_df)
    
    price_pred = price_data["model"].predict(X_input)[0]
    rent_pred = rent_data["model"].predict(X_input)[0]
    
    price_band = price_data["error_std"] * 1.5
    rent_band = rent_data["error_std"] * 1.5
    
    # Geospatial Comparables Filter:
    # 1. Calculate distance from user lat/lon to every property in dataset
    distances = df.apply(lambda row: haversine_distance(row['latitude'], row['longitude'], input_data['latitude'], input_data['longitude']), axis=1)
    df['dist_km'] = distances
    
    # 2. Filter to properties within a 25km radius
    nearby_df = df[df['dist_km'] <= 25.0].copy()
    
    # 3. If none found (user is in a complete dead zone), expand to 100km
    if nearby_df.empty:
        nearby_df = df[df['dist_km'] <= 100.0].copy()
        
    # 4. If STILL empty, just take the 10 closest geographically anywhere
    if nearby_df.empty:
        nearby_df = df.sort_values('dist_km').head(10).copy()
        
    # 5. Calculate Secondary Feature Similarity Score against the geographic shortlist
    nearby_df['area_diff_norm'] = abs(nearby_df['area_sqft'] - input_data['area_sqft']) / 1000.0
    nearby_df['bhk_diff_norm'] = abs(nearby_df['bhk'] - input_data['bhk']) * 0.5
    
    amenity_cols = ['has_parking', 'has_gym', 'has_pool', 'has_power_backup', 'has_security', 'has_lift', 'has_balcony']
    nearby_df['amenity_diff'] = 0
    for col in amenity_cols:
        nearby_df['amenity_diff'] += abs(nearby_df[col] - input_data[col])
    nearby_df['amenity_diff_norm'] = nearby_df['amenity_diff'] * 0.2
    
    # Geographic distance also penalizes score slightly to prioritize identical neighbors
    nearby_df['dist_norm'] = nearby_df['dist_km'] * 0.1 
    
    nearby_df['similarity_score'] = nearby_df['area_diff_norm'] + nearby_df['bhk_diff_norm'] + nearby_df['amenity_diff_norm'] + nearby_df['dist_norm']
    
    # Sort by similarity and return top 4
    comp_df = nearby_df.sort_values('similarity_score').head(4)
    
    # Cleanup dataset columns
    drop_cols = ['dist_km', 'area_diff_norm', 'bhk_diff_norm', 'amenity_diff', 'amenity_diff_norm', 'dist_norm', 'similarity_score']
    comparables = comp_df.drop(columns=[col for col in drop_cols if col in comp_df.columns]).to_dict(orient="records")
    
    return {
        "price": {
            "estimate": int(price_pred),
            "lower_bound": int(max(0, price_pred - price_band)),
            "upper_bound": int(price_pred + price_band)
        },
        "rent": {
            "estimate": int(rent_pred),
            "lower_bound": int(max(0, rent_pred - rent_band)),
            "upper_bound": int(rent_pred + rent_band)
        },
        "comparables": comparables,
        "model_info": {
            "name": "Geospatial Random Forest",
            "accuracy_r2": round((price_data.get("accuracy", 0.95)) * 100, 2)
        }
    }

if __name__ == "__main__":
    train_models()
