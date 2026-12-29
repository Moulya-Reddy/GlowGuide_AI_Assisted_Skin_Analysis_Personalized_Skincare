import requests
def climate(city):
    if not city: return None
    try:
        g = requests.get("https://geocoding-api.open-meteo.com/v1/search", params={"name": city, "count": 1}, timeout=4).json()["results"][0]
        w = requests.get("https://api.open-meteo.com/v1/forecast", params={"latitude": g["latitude"], "longitude": g["longitude"], "current": "temperature_2m,relative_humidity_2m", "daily": "uv_index_max", "forecast_days": 1}, timeout=4).json()
        hum, temp, uv = w["current"]["relative_humidity_2m"], w["current"]["temperature_2m"], w["daily"]["uv_index_max"][0]
    except Exception:
        return {"city": city, "notes": ["Could not look up local weather right now."]}
    n = []
    if hum < 40: n.append("Dry air today: favour a richer moisturizer and a hydrating serum, and go lighter on exfoliants.")
    if hum > 70: n.append("Humid today: lighter gel textures usually feel better.")
    if uv >= 6: n.append("High UV today: sunscreen is essential, reapply every 2 hours outdoors.")
    if temp < 5: n.append("Cold weather can weaken the barrier. Keep actives gentle.")
    return {"city": g["name"], "humidity": hum, "temp": temp, "uv": uv, "notes": n or ["Mild conditions today. Stick to your routine."]}
