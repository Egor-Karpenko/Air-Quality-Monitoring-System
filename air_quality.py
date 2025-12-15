#!/usr/bin/env python3
"""
Найпростіший сервер моніторингу якості повітря
Не потребує встановлення бібліотек!
"""

import json
import random
import time
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler

PORT = 8000

# Дані станцій Києва
STATIONS = [
    {"id": 1, "name": "Центр", "aqi": 45, "pm25": 12.3, "lat": 50.4501, "lng": 30.5234},
    {"id": 2, "name": "Печерськ", "aqi": 52, "pm25": 15.1, "lat": 50.4289, "lng": 30.5638},
    {"id": 3, "name": "Оболонь", "aqi": 38, "pm25": 9.8, "lat": 50.5164, "lng": 30.4981},
    {"id": 4, "name": "Дарниця", "aqi": 65, "pm25": 18.7, "lat": 50.4555, "lng": 30.6129},
    {"id": 5, "name": "Святошин", "aqi": 42, "pm25": 11.5, "lat": 50.4577, "lng": 30.3675},
    {"id": 6, "name": "Голосіїв", "aqi": 48, "pm25": 13.9, "lat": 50.3972, "lng": 30.5153},
]

class AirQualityHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path == '/api/data':
            self.send_json_data()
        else:
            self.send_html_page()
    
    def send_json_data(self):
        """Надсилає JSON з даними про якість повітря"""
        # Оновлюємо дані
        for station in STATIONS:
            change = random.uniform(-0.1, 0.1)
            station['aqi'] = max(10, min(150, station['aqi'] * (1 + change)))
            station['pm25'] = max(5, min(80, station['pm25'] * (1 + change)))
        
        avg_aqi = sum(s['aqi'] for s in STATIONS) / len(STATIONS)
        
        data = {
            "city": "Kyiv",
            "country": "Ukraine",
            "timestamp": datetime.now().isoformat(),
            "stations": STATIONS,
            "average_aqi": round(avg_aqi, 1),
            "health_advice": self.get_health_advice(avg_aqi)
        }
        
        self.send_response(200)
        self.send_header('Content-type', 'application/json')
        self.send_header('Access-Control-Allow-Origin', '*')
        self.end_headers()
        self.wfile.write(json.dumps(data).encode())
    
    def send_html_page(self):
        """Надсилає HTML сторінку з інтерфейсом"""
        html = """
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>🌍 Air Quality Monitor - Kyiv</title>
            <style>
                * { margin: 0; padding: 0; box-sizing: border-box; }
                body {
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                    min-height: 100vh;
                    padding: 20px;
                }
                .container {
                    max-width: 1200px;
                    margin: 0 auto;
                }
                .header {
                    background: rgba(255, 255, 255, 0.95);
                    padding: 40px;
                    border-radius: 20px;
                    margin-bottom: 30px;
                    box-shadow: 0 20px 60px rgba(0,0,0,0.1);
                    text-align: center;
                }
                h1 {
                    color: #333;
                    font-size: 3em;
                    margin-bottom: 10px;
                }
                .subtitle {
                    color: #666;
                    font-size: 1.2em;
                    margin-bottom: 20px;
                }
                .stats-bar {
                    display: flex;
                    justify-content: center;
                    gap: 20px;
                    margin: 20px 0;
                }
                .stat {
                    background: white;
                    padding: 15px 30px;
                    border-radius: 10px;
                    box-shadow: 0 5px 15px rgba(0,0,0,0.1);
                    text-align: center;
                    min-width: 150px;
                }
                .stat-value {
                    font-size: 2em;
                    font-weight: bold;
                    margin: 10px 0;
                }
                .aqi-good { color: #00e400; }
                .aqi-moderate { color: #ffff00; }
                .aqi-unhealthy { color: #ff7e00; }
                .aqi-bad { color: #ff0000; }
                .stations-grid {
                    display: grid;
                    grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
                    gap: 20px;
                    margin: 30px 0;
                }
                .station-card {
                    background: white;
                    padding: 25px;
                    border-radius: 15px;
                    box-shadow: 0 10px 30px rgba(0,0,0,0.1);
                    transition: transform 0.3s;
                }
                .station-card:hover {
                    transform: translateY(-5px);
                }
                .station-name {
                    font-size: 1.3em;
                    font-weight: bold;
                    margin-bottom: 10px;
                    color: #333;
                }
                .station-aqi {
                    font-size: 2em;
                    font-weight: bold;
                    margin: 15px 0;
                }
                .station-details {
                    color: #666;
                    font-size: 0.9em;
                }
                .station-details div {
                    margin: 5px 0;
                }
                .map-container {
                    background: white;
                    padding: 30px;
                    border-radius: 15px;
                    margin: 30px 0;
                    text-align: center;
                }
                .map-placeholder {
                    background: #f0f0f0;
                    height: 300px;
                    border-radius: 10px;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    font-size: 1.5em;
                    color: #666;
                    margin: 20px 0;
                }
                .controls {
                    text-align: center;
                    margin: 20px 0;
                }
                .update-btn {
                    background: #4CAF50;
                    color: white;
                    border: none;
                    padding: 15px 40px;
                    font-size: 1.1em;
                    border-radius: 50px;
                    cursor: pointer;
                    transition: background 0.3s;
                }
                .update-btn:hover {
                    background: #45a049;
                }
                .footer {
                    text-align: center;
                    color: white;
                    margin-top: 40px;
                    padding: 20px;
                }
                .time {
                    font-size: 1.1em;
                    color: #666;
                    margin-top: 10px;
                }
                .health-advice {
                    background: #fff3cd;
                    border-left: 4px solid #ffc107;
                    padding: 15px;
                    margin: 20px 0;
                    border-radius: 5px;
                }
            </style>
        </head>
        <body>
            <div class="container">
                <div class="header">
                    <h1>🌍 Air Quality Monitoring System</h1>
                    <div class="subtitle">Real-time air quality data for Kyiv, Ukraine</div>
                    
                    <div class="stats-bar">
                        <div class="stat">
                            <div>City Average AQI</div>
                            <div class="stat-value" id="avg-aqi">--</div>
                            <div id="avg-status">Loading...</div>
                        </div>
                        <div class="stat">
                            <div>Active Stations</div>
                            <div class="stat-value" id="station-count">--</div>
                            <div>Monitoring points</div>
                        </div>
                        <div class="stat">
                            <div>Last Update</div>
                            <div class="stat-value" id="last-update">--</div>
                            <div id="update-time">--</div>
                        </div>
                    </div>
                    
                    <div id="health-advice" class="health-advice">
                        Loading health recommendations...
                    </div>
                </div>
                
                <div class="map-container">
                    <h2>🗺️ Kyiv Air Quality Map</h2>
                    <div class="map-placeholder">
                        Interactive Map Visualization<br>
                        <small>(Stations shown with AQI color coding)</small>
                    </div>
                </div>
                
                <div class="controls">
                    <button class="update-btn" onclick="loadData()">
                        🔄 Update Data Now
                    </button>
                </div>
                
                <h2 style="color: white; margin: 30px 0 20px;">📊 Monitoring Stations</h2>
                <div class="stations-grid" id="stations-container">
                    <!-- Станції будуть додані через JavaScript -->
                </div>
                
                <div class="footer">
                    <p>Air Quality Monitoring System © 2024</p>
                    <p>Data updates every 10 seconds automatically</p>
                    <p>⚠️ This is a demonstration system with simulated data</p>
                </div>
            </div>
            
            <script>
                function getAqiColor(aqi) {
                    if (aqi <= 50) return 'aqi-good';
                    if (aqi <= 100) return 'aqi-moderate';
                    if (aqi <= 150) return 'aqi-unhealthy';
                    return 'aqi-bad';
                }
                
                function getAqiLabel(aqi) {
                    if (aqi <= 50) return 'Good';
                    if (aqi <= 100) return 'Moderate';
                    if (aqi <= 150) return 'Unhealthy for Sensitive Groups';
                    if (aqi <= 200) return 'Unhealthy';
                    return 'Hazardous';
                }
                
                function getAqiEmoji(aqi) {
                    if (aqi <= 50) return '😊';
                    if (aqi <= 100) return '🙂';
                    if (aqi <= 150) return '😷';
                    return '🚨';
                }
                
                function getHealthAdvice(aqi) {
                    if (aqi <= 50) return 'Ideal air quality. Perfect for outdoor activities.';
                    if (aqi <= 100) return 'Air quality is acceptable. Sensitive individuals should consider limiting prolonged outdoor exertion.';
                    if (aqi <= 150) return 'Members of sensitive groups may experience health effects. General public is less likely to be affected.';
                    return 'Everyone may begin to experience health effects. Limit outdoor activities.';
                }
                
                function formatStationCard(station) {
                    const aqiColor = getAqiColor(station.aqi);
                    const aqiLabel = getAqiLabel(station.aqi);
                    const emoji = getAqiEmoji(station.aqi);
                    
                    return `
                        <div class="station-card">
                            <div class="station-name">${station.name} ${emoji}</div>
                            <div class="station-aqi ${aqiColor}">
                                AQI: ${Math.round(station.aqi)}
                            </div>
                            <div class="station-details">
                                <div><strong>PM2.5:</strong> ${station.pm25.toFixed(1)} µg/m³</div>
                                <div><strong>Status:</strong> ${aqiLabel}</div>
                                <div><strong>Location:</strong> ${station.lat.toFixed(4)}, ${station.lng.toFixed(4)}</div>
                            </div>
                        </div>
                    `;
                }
                
                async function loadData() {
                    try {
                        console.log('Loading air quality data...');
                        const response = await fetch('/api/data');
                        const data = await response.json();
                        
                        // Оновлюємо заголовок
                        document.getElementById('avg-aqi').textContent = Math.round(data.average_aqi);
                        document.getElementById('avg-aqi').className = `stat-value ${getAqiColor(data.average_aqi)}`;
                        document.getElementById('avg-status').textContent = getAqiLabel(data.average_aqi);
                        document.getElementById('station-count').textContent = data.stations.length;
                        document.getElementById('last-update').textContent = new Date(data.timestamp).toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'});
                        
                        // Оновлюємо рекомендації
                        document.getElementById('health-advice').textContent = data.health_advice;
                        
                        // Оновлюємо станції
                        let stationsHtml = '';
                        data.stations.forEach(station => {
                            stationsHtml += formatStationCard(station);
                        });
                        document.getElementById('stations-container').innerHTML = stationsHtml;
                        
                        console.log('Data updated successfully!');
                        
                    } catch (error) {
                        console.error('Error loading data:', error);
                        document.getElementById('stations-container').innerHTML = `
                            <div style="color: white; text-align: center; grid-column: 1/-1; padding: 40px;">
                                <h3>⚠️ Error loading data</h3>
                                <p>Please check if the server is running and try again.</p>
                                <button onclick="loadData()" style="margin-top: 20px; padding: 10px 20px; background: white; border: none; border-radius: 5px; cursor: pointer;">
                                    Try Again
                                </button>
                            </div>
                        `;
                    }
                }
                
                // Завантажити дані при старті
                loadData();
                
                // Авто-оновлення кожні 10 секунд
                setInterval(loadData, 10000);
                
                // Показати час оновлення
                function updateTime() {
                    const now = new Date();
                    const timeString = now.toLocaleTimeString([], {hour: '2-digit', minute:'2-digit', second:'2-digit'});
                    const dateString = now.toLocaleDateString();
                    document.getElementById('update-time').textContent = `${dateString} ${timeString}`;
                }
                
                setInterval(updateTime, 1000);
                updateTime();
            </script>
        </body>
        </html>
        """
        
        self.send_response(200)
        self.send_header('Content-type', 'text/html')
        self.end_headers()
        self.wfile.write(html.encode())
    
    def get_health_advice(self, aqi):
        """Повертає рекомендації щодо здоров'я"""
        if aqi <= 50:
            return "Ideal air quality. Perfect for outdoor activities."
        elif aqi <= 100:
            return "Air quality is acceptable. Sensitive individuals should consider limiting prolonged outdoor exertion."
        elif aqi <= 150:
            return "Members of sensitive groups may experience health effects. General public is less likely to be affected."
        else:
            return "Everyone may begin to experience health effects. Limit outdoor activities."
    
    def log_message(self, format, *args):
        """Відключає стандартне логування"""
        pass

def main():
    print("=" * 60)
    print("🚀 AIR QUALITY MONITORING SYSTEM")
    print("=" * 60)
    print("Starting server...")
    print(f"🌐 Open in browser: http://localhost:{PORT}")
    print(f"📊 API endpoint: http://localhost:{PORT}/api/data")
    print("🔧 Using built-in Python HTTP server")
    print("🔄 Data updates automatically")
    print("⏹️  Press Ctrl+C to stop")
    print("=" * 60)
    
    try:
        server = HTTPServer(('', PORT), AirQualityHandler)
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n👋 Server stopped by user")
    except Exception as e:
        print(f"❌ Error: {e}")

if __name__ == '__main__':
    main()
    #!/usr/bin/env python3
"""
Версія для хостингу - змініть порт для хостинг-провайдерів
"""

import json
import random
import time
import os  # ДОДАЙТЕ ЦЕ
from datetime import datetime
from http.server import HTTPServer, BaseHTTPRequestHandler

# Автоматично визначаємо порт для хостингів
PORT = int(os.environ.get('PORT', 8000))  # ДОДАЙТЕ ЦЕ