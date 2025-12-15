from fastapi import FastAPI, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from typing import List, Optional
import requests
from datetime import datetime, timedelta
import asyncio
import json

app = FastAPI(title="Air Quality Monitoring API", version="1.0.0")

# Дозволити CORS для фронтенду
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # У продакшені замінити на конкретні домени
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Імітація бази даних в пам'яті
air_quality_data = {
    "kyiv": {
        "city": "Kyiv",
        "country": "UA",
        "measurements": [],
        "stations": [
            {"id": 1, "name": "Central Station", "lat": 50.4501, "lng": 30.5234},
            {"id": 2, "name": "Pechersk", "lat": 50.4289, "lng": 30.5638},
            {"id": 3, "name": "Obolon", "lat": 50.5164, "lng": 30.4981},
        ]
    }
}

# Генерація тестових даних
def generate_test_data():
    import random
    from datetime import datetime, timedelta
    
    measurements = []
    for i in range(100):
        timestamp = datetime.now() - timedelta(hours=i)
        measurements.append({
            "timestamp": timestamp.isoformat(),
            "pm25": random.uniform(5, 150),
            "pm10": random.uniform(10, 200),
            "no2": random.uniform(10, 100),
            "o3": random.uniform(20, 120),
            "so2": random.uniform(2, 50),
            "co": random.uniform(0.1, 5.0),
            "aqi": random.randint(20, 180),
            "station_id": random.choice([1, 2, 3])
        })
    return measurements

# Ініціалізуємо тестові дані
air_quality_data["kyiv"]["measurements"] = generate_test_data()

@app.get("/")
async def root():
    return {
        "message": "Air Quality Monitoring System API",
        "version": "1.0.0",
        "endpoints": {
            "current_data": "/api/v1/current/{city}",
            "historical": "/api/v1/historical/{city}",
            "stations": "/api/v1/stations/{city}",
            "forecast": "/api/v1/forecast/{city}"
        }
    }

@app.get("/api/v1/current/{city}")
async def get_current_air_quality(city: str):
    """Отримати поточні дані про якість повітря для міста"""
    city = city.lower()
    if city not in air_quality_data:
        raise HTTPException(status_code=404, detail="City not found")
    
    # Останні дані для кожної станції
    stations_data = {}
    for station in air_quality_data[city]["stations"]:
        station_measurements = [
            m for m in air_quality_data[city]["measurements"] 
            if m["station_id"] == station["id"]
        ]
        if station_measurements:
            latest = max(station_measurements, key=lambda x: x["timestamp"])
            stations_data[station["name"]] = latest
    
    return {
        "city": air_quality_data[city]["city"],
        "country": air_quality_data[city]["country"],
        "last_updated": datetime.now().isoformat(),
        "stations": stations_data,
        "average_aqi": sum(
            m["aqi"] for m in air_quality_data[city]["measurements"][:5]
        ) / min(5, len(air_quality_data[city]["measurements"]))
    }

@app.get("/api/v1/historical/{city}")
async def get_historical_data(
    city: str, 
    hours: Optional[int] = 24,
    parameter: Optional[str] = "pm25"
):
    """Отримати історичні дані"""
    city = city.lower()
    if city not in air_quality_data:
        raise HTTPException(status_code=404, detail="City not found")
    
    cutoff_time = datetime.now() - timedelta(hours=hours)
    filtered_data = [
        {
            "timestamp": m["timestamp"],
            "value": m.get(parameter, 0),
            "station_id": m["station_id"]
        }
        for m in air_quality_data[city]["measurements"]
        if datetime.fromisoformat(m["timestamp"]) >= cutoff_time
    ]
    
    return {
        "city": air_quality_data[city]["city"],
        "parameter": parameter,
        "hours": hours,
        "data": filtered_data[:100]  # Обмежуємо кількість точок
    }

@app.get("/api/v1/stations/{city}")
async def get_stations(city: str):
    """Отримати список станцій моніторингу"""
    city = city.lower()
    if city not in air_quality_data:
        raise HTTPException(status_code=404, detail="City not found")
    
    return air_quality_data[city]["stations"]

@app.get("/api/v1/forecast/{city}")
async def get_forecast(city: str):
    """Отримати прогноз якості повітря (AI)"""
    # Проста імітація AI прогнозу
    import random
    from datetime import datetime, timedelta
    
    forecasts = []
    for i in range(1, 13):  # 12 годин вперед
        hour = datetime.now() + timedelta(hours=i)
        base_aqi = random.uniform(30, 120)
        
        # Проста логіка: погіршення в години пік
        if 8 <= hour.hour <= 10 or 17 <= hour.hour <= 19:
            base_aqi *= 1.3
        
        forecasts.append({
            "timestamp": hour.isoformat(),
            "aqi": round(base_aqi, 1),
            "pm25": round(base_aqi * 0.7, 1),
            "pm10": round(base_aqi * 0.9, 1),
            "confidence": random.uniform(0.7, 0.95)
        })
    
    return {
        "city": city.capitalize(),
        "generated_at": datetime.now().isoformat(),
        "forecast_hours": 12,
        "forecasts": forecasts
    }

# Ендпоінт для оновлення даних (імітація)
@app.post("/api/v1/update/{city}")
async def update_air_data(city: str):
    """Оновити дані (імітація реального джерела)"""
    import random
    
    new_measurement = {
        "timestamp": datetime.now().isoformat(),
        "pm25": random.uniform(5, 150),
        "pm10": random.uniform(10, 200),
        "no2": random.uniform(10, 100),
        "o3": random.uniform(20, 120),
        "so2": random.uniform(2, 50),
        "co": random.uniform(0.1, 5.0),
        "aqi": random.randint(20, 180),
        "station_id": random.choice([1, 2, 3])
    }
    
    city = city.lower()
    if city not in air_quality_data:
        air_quality_data[city] = {
            "city": city.capitalize(),
            "country": "UA",
            "measurements": [],
            "stations": []
        }
    
    air_quality_data[city]["measurements"].insert(0, new_measurement)
    # Зберігаємо тільки останні 1000 вимірів
    air_quality_data[city]["measurements"] = air_quality_data[city]["measurements"][:1000]
    
    return {"status": "updated", "measurement": new_measurement}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)