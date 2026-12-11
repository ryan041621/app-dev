
import httpx
from schemas import WeatherResponse

async def fetch_weather(latitude: float, longitude: float) -> WeatherResponse:
    async with httpx.AsyncClient(timeout=5.0) as client:
            response = await client.get(
                "https://api.open-meteo.com/v1/forecast",
                params={
                    "latitude": 36.8,
                    "longitude": 127.1,
                    "current": "temperature_2m",
                },
            )
            data = response.json()

    return WeatherResponse(latitude=data['latitude'],
                              logintude=data['longitude'],
                              temperature=data['current']['temperature_2m'],
                              time=data['current']['time'])