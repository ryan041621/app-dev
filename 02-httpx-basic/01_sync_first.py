import httpx

url = "https://api.open-meteo.com/v1/forecast"
params = {
    "latitude": 37.5665,
    "longitude": 126.9780,
    "current": "temperature_2m",
}

response = httpx.get(url, params=params, timeout=10.0)

print("상태 코드:", response.status_code)
print("실제로 나간 주소:", response.request.url)

data = response.json()
print("현재 기온:", data["current"]["temperature_2m"], data["current_units"]["temperature_2m"])
print(response)
print('+'*100)
print(response.content)
print('+'*100)
print(response.headers)
print('+'*100)
print(response.text)