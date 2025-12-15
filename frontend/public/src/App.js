import React, { useState, useEffect } from "react";
import axios from "axios";
import { MapContainer, TileLayer, Marker, Popup, Circle } from "react-leaflet";
import { Line } from "react-chartjs-2";
import { ToastContainer, toast } from "react-toastify";
import "react-toastify/dist/ReactToastify.css";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend,
} from "chart.js";
import "./App.css";

ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  Title,
  Tooltip,
  Legend
);

const API_URL = "http://localhost:8000";

function App() {
  const [city, setCity] = useState("kyiv");
  const [currentData, setCurrentData] = useState(null);
  const [historicalData, setHistoricalData] = useState([]);
  const [stations, setStations] = useState([]);
  const [forecast, setForecast] = useState([]);
  const [selectedParameter, setSelectedParameter] = useState("pm25");
  const [loading, setLoading] = useState(false);

  const cities = [
    { id: "kyiv", name: "Kyiv" },
    { id: "lviv", name: "Lviv" },
    { id: "odesa", name: "Odesa" },
    { id: "kharkiv", name: "Kharkiv" },
  ];

  const parameters = [
    { id: "pm25", name: "PM2.5", unit: "µg/m³" },
    { id: "pm10", name: "PM10", unit: "µg/m³" },
    { id: "no2", name: "NO₂", unit: "ppb" },
    { id: "o3", name: "O₃", unit: "ppb" },
    { id: "aqi", name: "AQI", unit: "" },
  ];

  useEffect(() => {
    fetchData();
    // Оновлення даних кожні 60 секунд
    const interval = setInterval(fetchData, 60000);
    return () => clearInterval(interval);
  }, [city, selectedParameter]);

  const fetchData = async () => {
    setLoading(true);
    try {
      // Отримати поточні дані
      const currentResponse = await axios.get(
        `${API_URL}/api/v1/current/${city}`
      );
      setCurrentData(currentResponse.data);

      // Отримати історичні дані
      const historicalResponse = await axios.get(
        `${API_URL}/api/v1/historical/${city}?parameter=${selectedParameter}`
      );
      setHistoricalData(historicalResponse.data.data);

      // Отримати станції
      const stationsResponse = await axios.get(
        `${API_URL}/api/v1/stations/${city}`
      );
      setStations(stationsResponse.data);

      // Отримати прогноз
      const forecastResponse = await axios.get(
        `${API_URL}/api/v1/forecast/${city}`
      );
      setForecast(forecastResponse.data.forecasts);

      // Перевірити на високий AQI
      checkAirQualityAlert(currentResponse.data.average_aqi);
    } catch (error) {
      console.error("Error fetching data:", error);
      toast.error("Failed to fetch air quality data");
    } finally {
      setLoading(false);
    }
  };

  const checkAirQualityAlert = (aqi) => {
    if (aqi > 150) {
      toast.warning(`⚠️ Висока забрудненість повітря! AQI: ${aqi.toFixed(0)}`);
    } else if (aqi > 100) {
      toast.info(`ℹ️ Підвищена забрудненість повітря. AQI: ${aqi.toFixed(0)}`);
    }
  };

  const getAQIColor = (aqi) => {
    if (aqi <= 50) return "#00e400";
    if (aqi <= 100) return "#ffff00";
    if (aqi <= 150) return "#ff7e00";
    if (aqi <= 200) return "#ff0000";
    if (aqi <= 300) return "#8f3f97";
    return "#7e0023";
  };

  const getAQILabel = (aqi) => {
    if (aqi <= 50) return "Good";
    if (aqi <= 100) return "Moderate";
    if (aqi <= 150) return "Unhealthy for Sensitive Groups";
    if (aqi <= 200) return "Unhealthy";
    if (aqi <= 300) return "Very Unhealthy";
    return "Hazardous";
  };

  const chartData = {
    labels: historicalData
      .slice(0, 24)
      .map((d) =>
        new Date(d.timestamp).toLocaleTimeString([], {
          hour: "2-digit",
          minute: "2-digit",
        })
      )
      .reverse(),
    datasets: [
      {
        label: `${selectedParameter.toUpperCase()} (Last 24 hours)`,
        data: historicalData
          .slice(0, 24)
          .map((d) => d.value)
          .reverse(),
        borderColor: "rgb(75, 192, 192)",
        backgroundColor: "rgba(75, 192, 192, 0.2)",
        tension: 0.4,
      },
    ],
  };

  const forecastChartData = {
    labels: forecast.map((f) =>
      new Date(f.timestamp).toLocaleTimeString([], { hour: "2-digit" })
    ),
    datasets: [
      {
        label: "Forecasted AQI",
        data: forecast.map((f) => f.aqi),
        borderColor: "rgb(255, 99, 132)",
        backgroundColor: "rgba(255, 99, 132, 0.2)",
        tension: 0.4,
      },
    ],
  };

  const updateData = async () => {
    try {
      await axios.post(`${API_URL}/api/v1/update/${city}`);
      toast.success("Data updated successfully!");
      fetchData();
    } catch (error) {
      toast.error("Failed to update data");
    }
  };

  return (
    <div className="container-fluid">
      <ToastContainer position="top-right" autoClose={5000} />

      {/* Header */}
      <nav className="navbar navbar-dark bg-primary mb-4">
        <div className="container-fluid">
          <span className="navbar-brand mb-0 h1">
            🌍 Air Quality Monitoring System
          </span>
          <div className="d-flex">
            <select
              className="form-select me-2"
              value={city}
              onChange={(e) => setCity(e.target.value)}
            >
              {cities.map((c) => (
                <option key={c.id} value={c.id}>
                  {c.name}
                </option>
              ))}
            </select>
            <button
              className="btn btn-light"
              onClick={updateData}
              disabled={loading}
            >
              {loading ? "Loading..." : "🔄 Update"}
            </button>
          </div>
        </div>
      </nav>

      <div className="row">
        {/* Left Column - Current Data */}
        <div className="col-md-4">
          <div className="card mb-4">
            <div className="card-header bg-info text-white">
              <h5>📊 Current Air Quality - {city.toUpperCase()}</h5>
            </div>
            <div className="card-body">
              {currentData && (
                <>
                  <div className="text-center mb-3">
                    <div
                      className="display-4"
                      style={{
                        color: getAQIColor(currentData.average_aqi),
                      }}
                    >
                      {currentData.average_aqi.toFixed(0)}
                    </div>
                    <div className="h5">
                      {getAQILabel(currentData.average_aqi)}
                    </div>
                    <small className="text-muted">
                      Last updated:{" "}
                      {new Date(currentData.last_updated).toLocaleTimeString()}
                    </small>
                  </div>

                  <div className="mb-3">
                    <label className="form-label">Select Parameter:</label>
                    <select
                      className="form-select"
                      value={selectedParameter}
                      onChange={(e) => setSelectedParameter(e.target.value)}
                    >
                      {parameters.map((p) => (
                        <option key={p.id} value={p.id}>
                          {p.name} ({p.unit})
                        </option>
                      ))}
                    </select>
                  </div>

                  <h6>Station Measurements:</h6>
                  {Object.entries(currentData.stations || {}).map(
                    ([station, data]) => (
                      <div key={station} className="alert alert-secondary mb-2">
                        <strong>{station}:</strong> AQI: {data.aqi} | PM2.5:{" "}
                        {data.pm25.toFixed(1)} | PM10: {data.pm10.toFixed(1)}
                      </div>
                    )
                  )}
                </>
              )}
            </div>
          </div>

          <div className="card">
            <div className="card-header bg-success text-white">
              <h5>📈 12-Hour Forecast</h5>
            </div>
            <div className="card-body">
              <Line data={forecastChartData} />
            </div>
          </div>
        </div>

        {/* Middle Column - Map */}
        <div className="col-md-4">
          <div className="card mb-4" style={{ height: "500px" }}>
            <div className="card-header bg-warning text-dark">
              <h5>🗺️ Monitoring Stations Map</h5>
            </div>
            <div className="card-body p-0">
              <MapContainer
                center={[50.4501, 30.5234]}
                zoom={11}
                style={{ height: "100%", width: "100%" }}
              >
                <TileLayer
                  attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
                  url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                />
                {stations.map((station) => (
                  <Circle
                    key={station.id}
                    center={[station.lat, station.lng]}
                    radius={1000}
                    pathOptions={{
                      fillColor: getAQIColor(
                        currentData?.stations?.[station.name]?.aqi || 50
                      ),
                      color: "#000",
                      weight: 1,
                      opacity: 0.5,
                      fillOpacity: 0.6,
                    }}
                  >
                    <Popup>
                      <strong>{station.name}</strong>
                      <br />
                      {currentData?.stations?.[station.name] && (
                        <>
                          AQI: {currentData.stations[station.name].aqi}
                          <br />
                          PM2.5:{" "}
                          {currentData.stations[station.name].pm25.toFixed(1)}
                          <br />
                          PM10:{" "}
                          {currentData.stations[station.name].pm10.toFixed(1)}
                        </>
                      )}
                    </Popup>
                  </Circle>
                ))}
              </MapContainer>
            </div>
          </div>

          <div className="card">
            <div className="card-header bg-secondary text-white">
              <h5>📋 Stations List</h5>
            </div>
            <div className="card-body">
              <ul className="list-group">
                {stations.map((station) => (
                  <li key={station.id} className="list-group-item">
                    <strong>{station.name}</strong>
                    <br />
                    <small>
                      📍 Lat: {station.lat.toFixed(4)}, Lng:{" "}
                      {station.lng.toFixed(4)}
                    </small>
                  </li>
                ))}
              </ul>
            </div>
          </div>
        </div>

        {/* Right Column - Charts */}
        <div className="col-md-4">
          <div className="card mb-4">
            <div className="card-header bg-danger text-white">
              <h5>📊 Historical Data - {selectedParameter.toUpperCase()}</h5>
            </div>
            <div className="card-body">
              <Line data={chartData} />
            </div>
          </div>

          <div className="card">
            <div className="card-header bg-dark text-white">
              <h5>ℹ️ Air Quality Index Guide</h5>
            </div>
            <div className="card-body">
              <table className="table table-sm">
                <thead>
                  <tr>
                    <th>AQI</th>
                    <th>Level</th>
                    <th>Color</th>
                  </tr>
                </thead>
                <tbody>
                  {[0, 51, 101, 151, 201, 301].map((start, index) => {
                    const end = [50, 100, 150, 200, 300, 500][index];
                    const colors = [
                      "#00e400",
                      "#ffff00",
                      "#ff7e00",
                      "#ff0000",
                      "#8f3f97",
                      "#7e0023",
                    ];
                    const labels = [
                      "Good",
                      "Moderate",
                      "Unhealthy for SG",
                      "Unhealthy",
                      "Very Unhealthy",
                      "Hazardous",
                    ];

                    return (
                      <tr key={start}>
                        <td>
                          {start}-{end}
                        </td>
                        <td>{labels[index]}</td>
                        <td>
                          <div
                            style={{
                              width: "20px",
                              height: "20px",
                              backgroundColor: colors[index],
                              borderRadius: "3px",
                            }}
                          ></div>
                        </td>
                      </tr>
                    );
                  })}
                </tbody>
              </table>
            </div>
          </div>
        </div>
      </div>

      <footer className="mt-4 py-3 text-center text-muted border-top">
        <p>
          Air Quality Monitoring System © 2024 | Data updates every 60 seconds
        </p>
        <p>⚠️ This is a demo application with simulated data</p>
      </footer>
    </div>
  );
}

export default App;
