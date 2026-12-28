import { useEffect, useState } from "react";
import { CloudRain, CloudSun, Droplets, Wind } from "lucide-react";
import { api } from "../services/api";

export default function WeatherPage() {
  const [cities, setCities] = useState([]);
  const [selectedCityId, setSelectedCityId] = useState("");
  const [weather, setWeather] = useState(null);
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    api.cities({ popular: true })
      .then((list) => {
        const withCoords = list.filter((c) => c.latitude != null && c.longitude != null);
        setCities(withCoords);
        if (withCoords.length > 0) {
          setSelectedCityId(String(withCoords[0].id));
        }
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    const city = cities.find((c) => String(c.id) === String(selectedCityId));
    if (!city) return;
    setLoading(true);
    api.weather({ latitude: city.latitude, longitude: city.longitude, location_name: `${city.name}, ${city.state_name || ""}` })
      .then(setWeather)
      .catch(() => setWeather({ available: false, message: "Could not load weather right now." }))
      .finally(() => setLoading(false));
  }, [selectedCityId, cities]);

  return (
    <div className="flex-col gap-5">
      <div className="page-header">
        <div>
          <h1>Weather-Aware Advisor</h1>
          <p>Live 7-day forecasts, rain alerts, and indoor/outdoor travel recommendations powered by Open-Meteo.</p>
        </div>
        <select className="select" style={{ width: 260 }} value={selectedCityId} onChange={(e) => setSelectedCityId(e.target.value)}>
          {cities.map((c) => (
            <option key={c.id} value={c.id}>{c.name} ({c.state_name})</option>
          ))}
        </select>
      </div>

      {loading ? (
        <div className="center-loader"><div className="spinner" /><span>Fetching live forecast...</span></div>
      ) : weather && !weather.available ? (
        <div className="alert alert-warning">{weather.message || "Weather provider is temporarily unavailable."}</div>
      ) : weather?.current ? (
        <>
          <div className="card" style={{ background: "linear-gradient(135deg, #0f4c5c 0%, #1d7874 100%)", color: "#fff" }}>
            <div className="flex items-center justify-between flex-wrap gap-4">
              <div>
                <div className="text-sm" style={{ opacity: 0.85 }}>{weather.location}</div>
                <div style={{ fontSize: "2.8rem", fontWeight: 800, fontFamily: "var(--font-display)" }}>
                  {weather.current.temperature_c}°C
                </div>
                <div style={{ fontSize: "1.1rem", opacity: 0.92 }}>{weather.current.condition}</div>
              </div>
              <div className="flex gap-5 flex-wrap">
                <div className="flex items-center gap-2"><Droplets size={18} /> <span>{weather.current.humidity_percent}% humidity</span></div>
                <div className="flex items-center gap-2"><Wind size={18} /> <span>{weather.current.wind_kmh} km/h wind</span></div>
                <span className="badge" style={{ background: "rgba(255,255,255,0.2)", color: "#fff" }}>
                  {weather.provider} • {weather.data_type}
                </span>
              </div>
            </div>
          </div>

          {weather.advisory && (
            <div className={`alert ${weather.advisory.rain_alert ? "alert-warning" : "alert-success"} flex-col gap-1`}>
              <strong className="flex items-center gap-2">
                {weather.advisory.rain_alert ? <CloudRain size={17} /> : <CloudSun size={17} />}
                Activity Recommendation: {weather.advisory.activity_mode.replace(/_/g, " ")}
              </strong>
              {weather.advisory.suggestions?.map((s, i) => <span key={i}>• {s}</span>)}
            </div>
          )}

          {weather.forecast?.length > 0 && (
            <div>
              <h3 className="mb-3">7-Day Forecast</h3>
              <div className="grid-4">
                {weather.forecast.map((d) => (
                  <div key={d.date} className="card flex-col gap-2">
                    <div className="flex items-center justify-between">
                      <strong>{d.date}</strong>
                      {d.rain_alert && <span className="badge badge-warning">Rain</span>}
                    </div>
                    <div className="text-sm text-muted">{d.condition}</div>
                    <div style={{ fontSize: "1.2rem", fontWeight: 700, color: "var(--primary)" }}>
                      {d.temp_max_c}° / <span className="text-muted" style={{ fontWeight: 500 }}>{d.temp_min_c}°</span>
                    </div>
                    {d.precipitation_probability != null && (
                      <div className="text-xs text-muted">Precipitation chance: {d.precipitation_probability}%</div>
                    )}
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      ) : null}
    </div>
  );
}
