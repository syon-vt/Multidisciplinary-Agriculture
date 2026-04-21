import pytest
from fastapi.testclient import TestClient
from main import app

def test_ping_endpoint():
    with TestClient(app) as client:
        sensor_payload = {
            "temp": 35.5,
            "humidity": 40.0,
            "soil_moisture": 20.0,
            "light": 2000.0
        }
        
        response = client.post("/ping", json=sensor_payload)
        assert response.status_code == 200, response.text
        data = response.json()
        assert data["status"] == "success"
        assert "irrigation_ml" in data
        assert data["irrigation_ml"] >= 0.0

def test_trends_endpoint():
    with TestClient(app) as client:
        response = client.get("/trends")
        assert response.status_code == 200, response.text
        data = response.json()
        assert "data" in data
        assert isinstance(data["data"], list)
        
def test_validation_error():
    with TestClient(app) as client:
        # missing required fields
        response = client.post("/ping", json={"temp": 35.5})
        assert response.status_code == 422
