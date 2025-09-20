import requests

def weather_code_to_text(code):
    # See Open-Meteo docs for all codes; here are common ones:
    WMAP = {
        0: "Clear sky", 1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
        45: "Fog", 48: "Depositing rime fog", 51: "Light drizzle", 53: "Drizzle",
        55: "Dense drizzle", 56: "Light freezing drizzle", 57: "Dense freezing drizzle",
        61: "Slight rain", 63: "Rain", 65: "Heavy rain",
        66: "Light freezing rain", 67: "Heavy freezing rain", 71: "Slight snow", 73: "Snow",
        75: "Heavy snow", 77: "Snow grains", 80: "Slight rain showers", 81: "Rain showers",
        82: "Violent rain showers", 85: "Slight snow showers", 86: "Heavy snow showers",
        95: "Thunderstorm", 96: "Thunderstorm with slight hail", 99: "Thunderstorm with heavy hail"
    }
    return WMAP.get(code, "Unknown")

def get_weather_for_datetime(lat, lon, date, time):
    """
    Query Open-Meteo Historical API for weather at (lat, lon) on date, at the hour closest to time.
    Returns a summary string and a weather data dict.
    """
    url = (
        "https://archive-api.open-meteo.com/v1/archive"
        f"?latitude={lat}&longitude={lon}"
        f"&start_date={date}&end_date={date}"
        "&hourly=temperature_2m,precipitation,weathercode,windspeed_10m"
    )
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        # Convert time string to hour
        # Accepts 'HH:MM:SS'
        hour = int(str(time).split(":")[0])
        times = data["hourly"]["time"]  # e.g. ['2024-11-12T00:00', ...]
        idx = None
        # Find matching hour (timezone is UTC, Open-Meteo: beware!)
        for i, t in enumerate(times):
            # t[-5:] is "HH:MM"
            if t[-5:] == f"{hour:02d}:00":
                idx = i
                break
        if idx is None:
            idx = 0  # fallback if not found

        temp = data["hourly"]["temperature_2m"][idx]
        prec = data["hourly"]["precipitation"][idx]
        wind = data["hourly"]["windspeed_10m"][idx]
        code = data["hourly"]["weathercode"][idx]
        desc = weather_code_to_text(code)

        summary = f"Temperature: {temp}°C, Precipitation: {prec}mm, Wind: {wind}km/h, Condition: {desc}"
        return {
            "temperature": temp,
            "precipitation": prec,
            "windspeed": wind,
            "weathercode": code,
            "description": desc,
            "summary": summary
        }
    except Exception as e:
        print(f"Weather fetch error: {e}")
        return None