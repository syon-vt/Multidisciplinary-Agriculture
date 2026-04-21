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
            light REAL,
            weather_forecast TEXT,
            irrigation_ml REAL,
            pump_on INTEGER DEFAULT 0,
            water_pumped REAL DEFAULT 0.0
        )
    ''')
    c.execute('CREATE INDEX IF NOT EXISTS idx_timestamp ON history(timestamp DESC)')
    c.execute("PRAGMA table_info(history)")
    columns = [col[1] for col in c.fetchall()]
    if 'light' not in columns:
        c.execute("ALTER TABLE history ADD COLUMN light REAL")
    if 'pump_on' not in columns:
        c.execute("ALTER TABLE history ADD COLUMN pump_on INTEGER DEFAULT 0")
    if 'water_pumped' not in columns:
        c.execute("ALTER TABLE history ADD COLUMN water_pumped REAL DEFAULT 0.0")
    conn.commit()
    conn.close()

def insert_reading(temp: float, humidity: float, soil_moisture: float, light: float, weather_forecast: str, irrigation_ml: float, pump_on: bool, water_pumped: float):
    conn = get_connection()
    c = conn.cursor()
    c.execute('''
        INSERT INTO history (temp, humidity, soil_moisture, light, weather_forecast, irrigation_ml, pump_on, water_pumped)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (temp, humidity, soil_moisture, light, weather_forecast, irrigation_ml, int(pump_on), water_pumped))
    conn.commit()
    conn.close()

def get_trends(limit: int = 50) -> List[Dict]:
    conn = get_connection()
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    c.execute('''
        SELECT timestamp, temp, humidity, soil_moisture, light, weather_forecast, irrigation_ml, pump_on, water_pumped
        FROM history
        ORDER BY timestamp DESC
        LIMIT ?
    ''', (limit,))
    rows = c.fetchall()
    conn.close()
    return [dict(row) for row in rows]
