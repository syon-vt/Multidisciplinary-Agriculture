import numpy as np
from fastapi import FastAPI, HTTPException
import httpx
from datetime import datetime

from schemas import SensorData
import database
import model_utils

app = FastAPI(title="IoT Irrigation ML Backend")

# Placeholder key for OpenWeatherMap
WEATHER_API_KEY = "YOUR_OPENWEATHERMAP_API_KEY"
WEATHER_CITY = "Katpadi"  # Default city, could be parameter

ml_model = None

@app.on_event("startup")
def startup_event():
    global ml_model
    database.init_db()
    ml_model = model_utils.get_model()

async def get_current_weather() -> str:
    # Attempt to fetch weather
    url = f"https://api.openweathermap.org/data/2.5/weather?q={WEATHER_CITY}&appid={WEATHER_API_KEY}"
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            response = await client.get(url)
            if response.status_code == 200:
                data = response.json()
                return data["weather"][0]["main"]
            else:
                print(f"Weather API disabled or invalid key (Status: {response.status_code}), using fallback string 'Clear'")
                return "Clear" # fallback
    except Exception as e:
        print(f"Failed to fetch weather: {e}, using fallback string 'Clear'")
        return "Clear"

@app.post("/ping")
async def process_ping(sensor: SensorData):
    # 1. Fetch current weather forecast
    weather_cond = await get_current_weather()
    weather_numeric = model_utils.parse_weather_condition(weather_cond)
    
    # 2. Run prediction
    X = np.array([[sensor.temp, sensor.humidity, sensor.soil_moisture, weather_numeric]])
    irrigation_volume = ml_model.predict(X)[0]
    # Ensure it's bounded 0 - 500
    irrigation_volume = max(0.0, min(500.0, float(irrigation_volume)))
    
    # 3. Store in DB
    database.insert_reading(
        temp=sensor.temp,
        humidity=sensor.humidity,
        soil_moisture=sensor.soil_moisture,
        weather_forecast=weather_cond,
        irrigation_ml=irrigation_volume
    )
    
    return {
        "status": "success",
        "weather": weather_cond,
        "input_sensor_data": sensor.model_dump(),
        "irrigation_ml": irrigation_volume
    }

@app.get("/trends")
def get_trends():
    rows = database.get_trends()
    return {"data": rows}
