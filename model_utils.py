import os
import joblib
import random
import numpy as np
from sklearn.ensemble import RandomForestRegressor

MODEL_PATH = "soil_predictor.pkl"

def generate_synthetic_data(num_samples=1000):
    """
    Generate synthetic data for training the placeholder model.
    Inputs: temp, humidity, soil_moisture, weather_code
    Output: irrigation (0-500mL)
    """
    X = []
    y = []
    for _ in range(num_samples):
        temp = random.uniform(10.0, 45.0)
        humidity = random.uniform(20.0, 90.0)
        soil_moisture = random.uniform(0.0, 100.0)
        light = random.uniform(0.0, 4095.0)
        weather_code = random.randint(0, 2)
        
        base_water = 250.0 - (soil_moisture * 2.0) + (temp * 3.0) + (light * 0.01)
        if weather_code == 2:  # rain
            base_water -= 100.0
        elif weather_code == 0:  # sunny
            base_water += 50.0
            
        irrigation = max(0.0, min(500.0, base_water))
        irrigation += random.uniform(-10, 10)
        irrigation = max(0.0, min(500.0, irrigation))
        
        X.append([temp, humidity, soil_moisture, light, float(weather_code)])
        y.append(irrigation)
        
    return np.array(X), np.array(y)

def train_and_save_model():
    print("Training synthetic RandomForest model...")
    X, y = generate_synthetic_data()
    model = RandomForestRegressor(n_estimators=10, max_depth=5, random_state=42)
    model.fit(X, y)
    joblib.dump(model, MODEL_PATH)
    print(f"Model saved to {MODEL_PATH}")
    return model

def get_model():
    if os.path.exists(MODEL_PATH):
        try:
            return joblib.load(MODEL_PATH)
        except Exception as e:
            print(f"Error loading model: {e}. Retraining...")
            return train_and_save_model()
    else:
        return train_and_save_model()

def parse_weather_condition(condition: str) -> float:
    """Map string conditions to numbers for the model"""
    cond = condition.lower()
    if 'rain' in cond or 'storm' in cond or 'drizzle' in cond:
        return 2.0  # Rain predicted
    elif 'cloud' in cond or 'mist' in cond:
        return 1.0  # Cloudy
    else:
        return 0.0  # Clear or default
