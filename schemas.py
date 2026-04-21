from pydantic import BaseModel, Field

class SensorData(BaseModel):
    temp: float = Field(ge=0.0, le=50.0)
    humidity: float = Field(ge=20.0, le=90.0)
    soil_moisture: float = Field(ge=0.0, le=100.0)
    light: float = Field(ge=0.0, le=4095.0)
    pump_on: bool = Field(default=False)
    water_pumped: float = Field(default=0.0, ge=0.0)
