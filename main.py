import numpy as np
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import httpx
import asyncio
import openmeteo_requests
import requests_cache
from retry_requests import retry
from datetime import datetime
from os import getenv

from schemas import SensorData
import database
import model_utils

app = FastAPI(title="IoT Irrigation ML Backend")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Open-Meteo doesn't require an API key
# Using coordinates for Katpadi
LATITUDE = 12.98
LONGITUDE = 79.13

ml_model = None

@app.on_event("startup")
def startup_event():
    global ml_model
    database.init_db()
    ml_model = model_utils.get_model()

def get_current_weather_sync() -> str:
    try:
        # Setup the Open-Meteo API client with cache and retry on error
        cache_session = requests_cache.CachedSession('.cache', expire_after=3600)
        retry_session = retry(cache_session, retries=5, backoff_factor=0.2)
        openmeteo = openmeteo_requests.Client(session=retry_session)

        url = "https://api.open-meteo.com/v1/forecast"
        params = {
            "latitude": LATITUDE,
            "longitude": LONGITUDE,
            "current": "weather_code"
        }
        responses = openmeteo.weather_api(url, params=params)
        
        # Process response
        response = responses[0]
        current = response.Current()
        wmo_code = current.Variables(0).Value()
        
        # Map WMO code to our string categories
        if wmo_code in [51, 53, 55, 56, 57, 61, 63, 65, 66, 67, 80, 81, 82, 95, 96, 99]:
            return "Rain"
        elif wmo_code in [1, 2, 3, 45, 48]:
            return "Cloudy"
        else:
            return "Clear"
            
    except Exception as e:
        print(f"Failed to fetch weather from Open-Meteo: {e}")
        return "Clear"

async def get_current_weather() -> str:
    # Run the synchronous client in an executor so it doesn't block the async event loop
    loop = asyncio.get_event_loop()
    return await loop.run_in_executor(None, get_current_weather_sync)

@app.post("/ping")
async def process_ping(sensor: SensorData):
    # 1. Fetch current weather forecast
    weather_cond = await get_current_weather()
    weather_numeric = model_utils.parse_weather_condition(weather_cond)
    
    # 2. Run prediction
    X = np.array([[sensor.temp, sensor.humidity, sensor.soil_moisture, sensor.light, weather_numeric]])
    irrigation_volume = ml_model.predict(X)[0]
    # Ensure it's bounded 0 - 500
    irrigation_volume = max(0.0, min(500.0, float(irrigation_volume)))
    
    # Prevent feedback loop: If the pump is already running, return 0ml
    # so the ESP32 doesn't trigger a new watering cycle while already watering.
    if sensor.pump_on:
        irrigation_volume = 0.0
        
    # 3. Store in DB
    database.insert_reading(
        temp=sensor.temp,
        humidity=sensor.humidity,
        soil_moisture=sensor.soil_moisture,
        light=sensor.light,
        weather_forecast=weather_cond,
        irrigation_ml=irrigation_volume,
        pump_on=sensor.pump_on,
        water_pumped=sensor.water_pumped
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
