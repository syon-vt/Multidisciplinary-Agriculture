from pydantic import BaseModel

class SensorData(BaseModel):
    temp: float
    humidity: float
    soil_moisture: float
