# agents/location_agent.py
import os
import requests

GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"


def _verify_via_nominatim(location_name: str):
    """
    Free location check using OpenStreetMap Nominatim API. No key needed.
    Returns (risk, reasons).
    """
    try:
        params = {
            "q": location_name,
            "format": "json",
            "limit": 1,
        }
        headers = {"User-Agent": "FakeJobDetector/1.0 (educational project)"}
        res = requests.get(NOMINATIM_URL, params=params, headers=headers, timeout=8)
        data = res.json()

        if not data:
            return 30, [f"Location '{location_name}' NOT found on OpenStreetMap"], "Not Found"

        place = data[0]
        display = place.get("display_name", location_name)
        return 0, [f"Location verified via OpenStreetMap: '{display}'"], display

    except Exception as e:
        return 15, [f"OpenStreetMap location check failed for '{location_name}': {e}"], "Not Found"


def _verify_via_google(location_name: str):
    """
    Location check using Google Maps Geocoding API.
    Only called when GOOGLE_API_KEY is set.
    Returns (risk, reasons).
    """
    try:
        url = (
            f"https://maps.googleapis.com/maps/api/geocode/json"
            f"?address={requests.utils.quote(location_name)}&key={GOOGLE_API_KEY}"
        )
        res = requests.get(url, timeout=8).json()

        if res.get("status") != "OK" or not res.get("results"):
            return 30, [f"Location '{location_name}' NOT found on Google Maps"], "Not Found"

        coords = res["results"][0]["geometry"]["location"]
        formatted = res["results"][0].get("formatted_address", location_name)
        return 0, [
            f"Location verified via Google Maps: '{formatted}' → ({coords['lat']}, {coords['lng']})"
        ], formatted

    except Exception as e:
        return 15, [f"Google Maps location check error for '{location_name}': {e}"], "Not Found"


def verify_location(location_name: str):
    """
    Verify a location automatically.
    - Uses Google Maps API if GOOGLE_API_KEY is set.
    - Falls back to OpenStreetMap Nominatim (free, no key) automatically.
    """
    if not location_name or location_name == "Not Found":
        return 0, ["No location to verify"], "Not Found"

    if GOOGLE_API_KEY:
        return _verify_via_google(location_name)
    else:
        # Free automatic fallback — always works with no configuration
        return _verify_via_nominatim(location_name)
