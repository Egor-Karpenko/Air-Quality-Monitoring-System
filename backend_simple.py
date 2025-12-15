# backend_simple.py
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
import random
from datetime import datetime
import threading
import time

app = Flask(__name__, static_folder='.')
CORS(app)

# Демо дані
stations = [
    {"id": 1, "name": "Центр Києва", "lat": 50.4501, "lng": 30.5234, "aqi": 45, "pm25": 12.3},
    {"id": 2, "name": "Печерськ", "lat": 50.4289, "lng": 30.5638, "aqi": 52, "pm25": 15.1},
    {"id": 3, "name": "Оболонь", "lat": 50.5164, "lng": 30.4981, "aqi": 38, "pm25": 9.8},
    {"id": 4, "name": "Дарниця", "lat": 50.4555, "lng": 30.6129, "aqi": 65, "pm25": 18.7},
]

# Автоматичне оновлення даних
def update_data():
    while True:
        for station in stations:
            # Реалістичні зміни
            change = random.uniform(-0.1, 0.1)
            station['aqi'] = max(10, min(200, station['aqi'] * (1 + change)))
            station['pm25'] = max(5, min(80, station['pm25'] * (1 + change)))
        time.sleep(30)  # Оновлюємо кожні 30 секунд

# Запуск фонового потоку
thread = threading.Thread(target=update_data, daemon=True)
thread.start()

@app.route('/')
def index():
    return send_from_directory('.', 'index.html')

@app.route('/api/data')
def get_data():
    return jsonify({
        "city": "Kyiv",
        "timestamp": datetime.now().isoformat(),
        "stations": stations,
        "average_aqi": sum(s['aqi'] for s in stations) / len(stations)
    })

@app.route('/api/forecast')
def get_forecast():
    forecast = []
    for i in range(12):
        forecast.append({
            "hour": i + 1,
            "aqi": random.randint(40, 70),
            "pm25": random.uniform(10, 25)
        })
    return jsonify({"forecast": forecast})

if __name__ == '__main__':
    print("🚀 Сервер запущено на http://localhost:5000")
    print("🌐 Відкрийте браузер за адресою: http://localhost:5000")
    app.run(debug=True, port=5000)
    