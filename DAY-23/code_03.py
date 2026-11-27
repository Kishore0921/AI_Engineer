#OPENWEATHER_API_KEY="your-openweather-api-key" # Needed for Program 3
'''
import os
import json
import requests
from openai import OpenAI

client = OpenAI()
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")

# --- 1. External API Tool ---
def get_live_weather(city: str, units: str = "metric") -> str:
    """Fetch real-time weather data for a city from OpenWeatherMap."""
    if not OPENWEATHER_API_KEY:
        return "Error: OPENWEATHER_API_KEY environment variable is not set."

    url = "https://openweathermap.org"
    params = {
        "q": city,
        "appid": OPENWEATHER_API_KEY,
        "units": units
    }

    try:
        response = requests.get(url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        weather_summary = {
            "city": data["name"],
            "country": data["sys"]["country"],
            "temperature": f"{data['main']['temp']}°{'C' if units == 'metric' else 'F'}",
            "feels_like": f"{data['main']['feels_like']}°{'C' if units == 'metric' else 'F'}",
            "humidity": f"{data['main']['humidity']}%",
            "condition": data["weather"]["description"],
            "wind_speed": f"{data['wind']['speed']} {'m/s' if units == 'metric' else 'mph'}"
        }
        return json.dumps(weather_summary)

    except requests.exceptions.HTTPError as http_err:
        return f"Weather API HTTP error: {http_err}"
    except Exception as err:
        return f"Failed to fetch weather: {err}"

WEATHER_TOOL = [
    {
        "type": "function",
        "function": {
            "name": "get_live_weather",
            "description": "Retrieve current live weather conditions for a specific city.",
            "parameters": {
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "City name, optionally with country code (e.g., 'Bengaluru,IN' or 'Tokyo')."
                    },
                    "units": {
                        "type": "string",
                        "enum": ["metric", "imperial"],
                        "description": "Use 'metric' for Celsius or 'imperial' for Fahrenheit."
                    }
                },
                "required": ["city"]
            }
        }
    }
]

# --- 2. Agent Runner ---
def ask_weather_agent(user_question: str):
    messages = [
        {
            "role": "system",
            "content": "You are a helpful weather assistant. Fetch live weather data and give practical advice based on the conditions."
        },
        {"role": "user", "content": user_question}
    ]

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=messages,
        tools=WEATHER_TOOL
    )

    msg = response.choices.message
    if msg.tool_calls:
        messages.append(msg)
        for call in msg.tool_calls:
            args = json.loads(call.function.arguments)
            print(f"[API Call] Fetching live weather for: {args}")

            api_result = get_live_weather(**args)
            print(f"[API Response] {api_result}\n")

            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "name": call.function.name,
                "content": api_result
            })

        final_reply = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages
        )
        return final_reply.choices.message.content

    return msg.content

if __name__ == "__main__":
    prompt = "What's the current weather in Bengaluru right now, and should I carry an umbrella?"
    print(f"User: {prompt}\n" + "-" * 50)
    print(ask_weather_agent(prompt))
'''