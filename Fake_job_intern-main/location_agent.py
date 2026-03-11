# agents/location_agent.py
import os
import requests

GOOGLE_API_KEY = os.getenv("GEMINAI_API_KEY")  # Make sure you exported this key

def verify_location(location_name: str):
    risk = 0
    reasons = []

    try:
        url = f"https://maps.googleapis.com/maps/api/geocode/json?address={location_name}&key={GOOGLE_API_KEY}"
        res = requests.get(url).json()

        if res['status'] != 'OK' or len(res.get('results', [])) == 0:
            risk += 1.0
            reasons.append(f"Location '{location_name}' not found")
        else:
            coords = res['results'][0]['geometry']['location']
            reasons.append(f"Location found: lat={coords['lat']}, lng={coords['lng']}")

    except Exception as e:
        risk += 1.0
        reasons.append(f"Error checking location: {e}")

    return min(risk, 1.0), reasons
