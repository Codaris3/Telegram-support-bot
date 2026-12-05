import httpx

async def get_weather(city:  str) -> str:
    """Gets weather for a specific city using Open-Meteo API"""
    async with httpx.AsyncClient() as client:
        try:
#Step 1 get cordinates of te city
            geo_url = ("https://geocoding-api.open-meteo.com/v1/search")
            geo_params = {"name": city, "count": 1, "language": "en", "format": "json"}

            geo_resp = await client.get(geo_url, params=geo_params)
            geo_data = geo_resp.json()

            #If town is not in database
            if not geo_data.get("results"):
                return f"❌ Could not find the city: {city}"

            #get cordinates
            lat=geo_data["results"][0]["latitude"]
            lon=geo_data["results"][0]["longitude"]
            city_name=geo_data["results"][0]["name"]

            #Step 2 get weather through corinates
            weather_url = "https://api.open-meteo.com/v1/forecast"
            weather_params = {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,wind_speed_10m", #what we want to know
            "timezone": 'auto'
            }

            weather_resp = await client.get(weather_url, params=weather_params)
            weather_data = weather_resp.json()

            #asking for the rusult
            current=weather_data['current']
            temp =current['temperature_2m']
            wind=current['wind_speed_10m']

            return (f'🌍 Weather in {city_name}:\n'
                f'🌡️ Temperature: {temp}°C\n'
                f'💨 Wind speed: {wind} km/h')

        except Exception as e:
            print(f"Weather API error {e}")
            return "I could not fetch the weather right now"








