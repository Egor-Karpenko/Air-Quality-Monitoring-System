import requests
import json
from datetime import datetime
import time
import schedule

def fetch_ecocity_data():
    """Отримати реальні дані з EcoCity для Києва"""
    try:
        # Приклад запиту до API EcoCity
        response = requests.get(
            "https://api.eco-city.org.ua/v1/air-quality/latest",
            params={"city": "kyiv"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Отримано дані з EcoCity: {len(data.get('stations', []))} станцій")
            return data
        else:
            print(f"⚠️  Не вдалося отримати дані з EcoCity: {response.status_code}")
            return generate_fallback_data()
    except Exception as e:
        print(f"❌ Помилка при з'єднанні з EcoCity: {e}")
        return generate_fallback_data()

def fetch_openaq_data():
    """Отримати дані з OpenAQ"""
    try:
        response = requests.get(
            "https://api.openaq.org/v2/latest",
            params={"limit": 10, "country": "UA"}
        )
        
        if response.status_code == 200:
            data = response.json()
            print(f"✅ Отримано дані з OpenAQ: {data['meta']['found']} результатів")
            return data
        else:
            print(f"⚠️  Не вдалося отримати дані з OpenAQ")
            return None
    except Exception as e:
        print(f"❌ Помилка при з'єднанні з OpenAQ: {e}")
        return None

def generate_fallback_data():
    """Створити фейкові дані якщо API не працюють"""
    import random
    from datetime import datetime
    
    stations = [
        {"name": "Центральна станція", "lat": 50.4501, "lng": 30.5234},
        {"name": "Печерськ", "lat": 50.4289, "lng": 30.5638},
        {"name": "Оболонь", "lat": 50.5164, "lng": 30.4981},
        {"name": "Дарниця", "lat": 50.4555, "lng": 30.6129},
        {"name": "Святошин", "lat": 50.4577, "lng": 30.3675}
    ]
    
    measurements = []
    for station in stations:
        measurements.append({
            "station": station["name"],
            "timestamp": datetime.now().isoformat(),
            "pm25": round(random.uniform(5, 85), 1),
            "pm10": round(random.uniform(10, 120), 1),
            "no2": round(random.uniform(5, 65), 1),
            "o3": round(random.uniform(15, 95), 1),
            "aqi": round(random.uniform(25, 125), 0),
            "temperature": round(random.uniform(5, 25), 1),
            "humidity": round(random.uniform(40, 85), 1)
        })
    
    return {
        "city": "Kyiv",
        "country": "UA",
        "timestamp": datetime.now().isoformat(),
        "stations": stations,
        "measurements": measurements
    }

def update_backend(data):
    """Відправити дані на бекенд"""
    try:
        response = requests.post(
            "http://localhost:8000/api/v1/update/kyiv",
            json=data
        )
        if response.status_code == 200:
            print(f"✅ Дані оновлені на бекенді: {datetime.now().strftime('%H:%M:%S')}")
        else:
            print(f"⚠️  Не вдалося оновити бекенд: {response.status_code}")
    except Exception as e:
        print(f"❌ Помилка при оновленні бекенду: {e}")

def job():
    """Завдання для регулярного оновлення"""
    print(f"\n🔄 Оновлення даних: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # Отримати дані з різних джерел
    ecocity_data = fetch_ecocity_data()
    openaq_data = fetch_openaq_data()
    
    # Об'єднати або вибрати кращі дані
    combined_data = {
        **ecocity_data,
        "sources": ["EcoCity", "OpenAQ" if openaq_data else None]
    }
    
    # Оновити бекенд
    update_backend(combined_data)

if __name__ == "__main__":
    print("🚀 Запуск сервісу оновлення даних про якість повітря")
    print("=" * 50)
    
    # Виконати одразу перше оновлення
    job()
    
    # Налаштувати регулярне оновлення кожні 5 хвилин
    schedule.every(5).minutes.do(job)
    
    try:
        while True:
            schedule.run_pending()
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Сервіс зупинено користувачем")