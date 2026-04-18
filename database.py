import sqlite3
from typing import List, Dict

DB_PATH = 'garden.db'

def get_connection():
    return sqlite3.connect(DB_PATH)

def init_db():
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            temp REAL,
            humidity REAL,
            soil_moisture REAL,
            weather_forecast TEXT,
            irrigation_ml REAL
        )
    ''')
    conn.commit()
    conn.close()

def insert_reading(temp: float, humidity: float, soil_moisture: float, weather_forecast: str, irrigation_ml: float):
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
        INSERT INTO history (temp, humidity, soil_moisture, weather_forecast, irrigation_ml)
        VALUES (?, ?, ?, ?, ?)
    ''', (temp, humidity, soil_moisture, weather_forecast, irrigation_ml))
    conn.commit()
    conn.close()

def get_trends(limit: int = 50) -> List[Dict]:
    conn = get_connection()
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('''
        SELECT timestamp, temp, humidity, soil_moisture, weather_forecast, irrigation_ml
        FROM history
        ORDER BY timestamp DESC
        LIMIT ?
    ''', (limit,))
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]
