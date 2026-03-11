import requests
from bs4 import BeautifulSoup

def scrape_website(url: str):
    try:
        r = requests.get(url, timeout=5)
        if r.status_code != 200:
            return 1.0, "Website unreachable"
        if "contact" not in r.text.lower():
            return 0.5, "Contact info missing"
        return 0.0, "Website looks okay"
    except:
        return 1.0, "Error accessing website"
