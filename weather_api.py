

import logging
import requests
from typing import Optional

logger = logging.getLogger("homework")

# ===================================================================
#  Weather Tool Configuration
# ===================================================================

WEATHER_KEYWORDS = (
    "weather", "temperature", "temp", "humid", "humidity", "rain", 
    "wind", "forecast", "climate", "how's the weather", "whats the weather"
)

# Open-Meteo API endpoint (free, no auth needed)
WEATHER_API_URL = "https://api.open-meteo.com/v1/forecast"

# Default location: New Delhi, India
DEFAULT_LAT = 28.7041
DEFAULT_LON = 77.1025
DEFAULT_LOCATION = "New Delhi"


def _is_weather_query(transcript: str) -> bool:
    """True if the user is asking about weather."""
    text = transcript.strip().lower()
    return any(kw in text for kw in WEATHER_KEYWORDS)


def _get_weather_info() -> str:
    """
    Fetch current weather from Open-Meteo API and return a TTS-friendly string.
    
    Returns:
        A short, readable weather description (e.g., "It's 28 degrees with clear skies")
    """
    try:
        params = {
            "latitude": DEFAULT_LAT,
            "longitude": DEFAULT_LON,
            "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
            "timezone": "IST",
        }
        
        response = requests.get(WEATHER_API_URL, params=params, timeout=5)
        response.raise_for_status()
        
        data = response.json()
        current = data.get("current", {})
        
        temp = current.get("temperature_2m", "unknown")
        humidity = current.get("relative_humidity_2m", "unknown")
        wind = current.get("wind_speed_10m", "unknown")
        weather_code = current.get("weather_code", 0)
        
        # Map WMO weather codes to descriptions
        weather_descriptions = {
            0: "clear sky",
            1: "mainly clear",
            2: "partly cloudy",
            3: "overcast",
            45: "foggy",
            48: "foggy with rime",
            51: "light drizzle",
            53: "moderate drizzle",
            55: "dense drizzle",
            61: "light rain",
            63: "moderate rain",
            65: "heavy rain",
            71: "light snow",
            73: "moderate snow",
            75: "heavy snow",
            77: "snow grains",
            80: "light showers",
            81: "moderate showers",
            82: "violent showers",
            85: "light snow showers",
            86: "heavy snow showers",
            95: "thunderstorm",
            96: "thunderstorm with hail",
            99: "thunderstorm with large hail",
        }
        
        weather_desc = weather_descriptions.get(weather_code, "unknown conditions")
        
        # Build a TTS-friendly response
        reply = f"In {DEFAULT_LOCATION}, it's {temp} degrees with {weather_desc}. Humidity is {humidity} percent."
        logger.info(f"Weather API → \"{reply}\"")
        return reply
        
    except Exception as e:
        logger.error(f"Weather API error: {e}")
        return f"Sorry, I couldn't fetch the weather right now. Please try again."


def _get_weather_reply(transcript: str, history: list) -> Optional[tuple[str, list]]:
    """
    If the user asked about weather, return (reply, updated_history). Else None.
    When we skip the LLM, we still update history so the next turn has context.
    
    Args:
        transcript: what the user said
        history:    conversation history
        
    Returns:
        (reply_text, updated_history) or None if not a weather query
    """
    if not _is_weather_query(transcript):
        return None
    
    reply = _get_weather_info()
    logger.info(f"Tool (weather) → \"{reply}\"")
    
    updated_history = list(history)
    updated_history.append({"role": "user", "parts": [transcript]})
    updated_history.append({"role": "model", "parts": [reply]})
    
    return reply, updated_history
