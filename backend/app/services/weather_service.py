"""Weather-aware travel service supporting OpenWeather and free Open-Meteo API."""

import logging

import httpx

from app.core.config import settings

logger = logging.getLogger("wayfinder.weather")

WMO_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
}


def _recommendations(temp_c: float | None, rain_prob: float | None, condition: str) -> dict:
    tips: list[str] = []
    rain_alert = False
    mode = "outdoor"

    if (rain_prob is not None and rain_prob >= 50) or any(
        w in condition.lower() for w in ["rain", "drizzle", "storm", "shower"]
    ):
        rain_alert = True
        mode = "indoor_preferred"
        tips.append("High chance of rain — prioritize museums, heritage interiors, cafés, or covered markets.")
        tips.append("Carry a compact umbrella, waterproof bag cover, and quick-dry footwear.")
    if temp_c is not None and temp_c >= 35:
        mode = "early_late_outdoor" if mode == "outdoor" else mode
        tips.append("Warm conditions expected — schedule outdoor sightseeing before 10:30 AM or after 4:30 PM.")
        tips.append("Stay hydrated and carry sunscreen and a hat.")
    elif temp_c is not None and temp_c <= 10:
        tips.append("Chilly weather — pack thermal layers, a warm jacket, and comfortable boots.")
    if not tips:
        tips.append("Great conditions for outdoor sightseeing, walking tours, and scenic viewpoints.")

    return {
        "activity_mode": mode,
        "rain_alert": rain_alert,
        "suggestions": tips,
    }


async def fetch_weather(latitude: float, longitude: float, location_name: str | None = None) -> dict:
    provider_pref = (settings.weather_provider or "auto").lower()

    if provider_pref in ("auto", "openweather") and settings.openweather_api_key:
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                cur = await client.get(
                    "https://api.openweathermap.org/data/2.5/weather",
                    params={
                        "lat": latitude,
                        "lon": longitude,
                        "appid": settings.openweather_api_key,
                        "units": "metric",
                    },
                )
                cur.raise_for_status()
                data = cur.json()
            temp = data["main"]["temp"]
            cond = data["weather"][0]["description"].title()
            rec = _recommendations(temp, None, cond)
            return {
                "available": True,
                "provider": "openweather",
                "data_type": "live_current",
                "location": location_name or data.get("name") or f"{latitude}, {longitude}",
                "latitude": latitude,
                "longitude": longitude,
                "current": {
                    "temperature_c": temp,
                    "humidity_percent": data["main"].get("humidity"),
                    "wind_kmh": round(data.get("wind", {}).get("speed", 0) * 3.6, 1),
                    "condition": cond,
                },
                "forecast": [],
                "advisory": rec,
            }
        except Exception as exc:
            logger.warning("OpenWeather failed (%s); trying Open-Meteo.", exc)

    # Free Open-Meteo API (no key required)
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": latitude,
                    "longitude": longitude,
                    "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
                    "daily": "weather_code,temperature_2m_max,temperature_2m_min,precipitation_probability_max",
                    "forecast_days": 7,
                    "timezone": "auto",
                },
            )
            resp.raise_for_status()
            data = resp.json()

        current = data.get("current", {})
        cur_code = current.get("weather_code", 0)
        cur_cond = WMO_CODES.get(cur_code, "Variable conditions")

        daily = data.get("daily", {})
        dates = daily.get("time", [])
        codes = daily.get("weather_code", [])
        max_t = daily.get("temperature_2m_max", [])
        min_t = daily.get("temperature_2m_min", [])
        rain_p = daily.get("precipitation_probability_max", [])

        forecast = []
        for i, dt in enumerate(dates):
            c = WMO_CODES.get(codes[i] if i < len(codes) else 0, "Variable")
            rp = rain_p[i] if i < len(rain_p) else None
            hi = max_t[i] if i < len(max_t) else None
            lo = min_t[i] if i < len(min_t) else None
            forecast.append(
                {
                    "date": dt,
                    "condition": c,
                    "temp_max_c": hi,
                    "temp_min_c": lo,
                    "precipitation_probability": rp,
                    "rain_alert": bool(rp is not None and rp >= 50),
                }
            )

        today_rain = forecast[0]["precipitation_probability"] if forecast else None
        rec = _recommendations(current.get("temperature_2m"), today_rain, cur_cond)

        return {
            "available": True,
            "provider": "open_meteo",
            "data_type": "live_forecast",
            "location": location_name or f"{latitude:.3f}, {longitude:.3f}",
            "latitude": latitude,
            "longitude": longitude,
            "current": {
                "temperature_c": current.get("temperature_2m"),
                "humidity_percent": current.get("relative_humidity_2m"),
                "wind_kmh": current.get("wind_speed_10m"),
                "condition": cur_cond,
            },
            "forecast": forecast,
            "advisory": rec,
        }
    except Exception as exc:
        logger.warning("Open-Meteo weather unavailable: %s", exc)
        return {
            "available": False,
            "provider": "unavailable",
            "data_type": "unavailable",
            "location": location_name or f"{latitude:.3f}, {longitude:.3f}",
            "latitude": latitude,
            "longitude": longitude,
            "current": None,
            "forecast": [],
            "message": "Live weather data is currently unavailable. Please retry shortly.",
            "advisory": {
                "activity_mode": "unknown",
                "rain_alert": False,
                "suggestions": [
                    "Live forecast could not be loaded — pack versatile layers and check local weather before outdoor treks."
                ],
            },
        }
