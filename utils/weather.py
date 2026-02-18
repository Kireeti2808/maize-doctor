import requests

def get_weather_emoji(condition):
    condition = condition.lower()
    if "sun" in condition or "clear" in condition: return "☀️"
    elif "rain" in condition or "shower" in condition: return "🌧️"
    elif "cloud" in condition: return "☁️"
    elif "storm" in condition or "thunder" in condition: return "⛈️"
    elif "snow" in condition: return "❄️"
    else: return "🌤️"

def get_weather(location):
    if not location: return None
    try:
        url = f"https://wttr.in/{location}?format=%t|%h|%p|%C&M"
        response = requests.get(url)
        if response.status_code == 200:
            data = response.text.split("|")
            temp = data[0].strip()
            if "F" in temp:
                 val = float(''.join(filter(str.isdigit, temp)))
                 temp = f"{int((val - 32) * 5/9)}°C"
            
            return {
                "temp": temp, 
                "humidity": data[1].strip(), 
                "precip": data[2].strip(), 
                "condition": data[3].strip(),
                "icon": get_weather_emoji(data[3].strip())
            }
    except: return None
    return None
