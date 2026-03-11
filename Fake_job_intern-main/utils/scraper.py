# utils/scraper.py
import requests
from bs4 import BeautifulSoup

SCAM_KEYWORDS = [
    "high salary", "guaranteed", "limited spots", "apply now",
    "work from home", "no experience", "earn from home",
    "pay registration", "upfront fee", "wire transfer",
    "urgent hiring", "act now", "easy money", "100% guaranteed",
]

def scrape_website(url, location_name=None):
    """
    Scrape a URL, check for scam keywords, HTTPS, and optionally location.
    Returns risk (0-30 scale) and reasons list.
    """
    risk = 0
    reasons = []
    try:
        # Ensure HTTPS
        if not url.startswith("https://"):
            risk += 10
            reasons.append(f"URL does not use HTTPS: {url}")

        res = requests.get(url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
        if res.status_code != 200:
            risk += 5
            reasons.append(f"Website returned non-200 status: {res.status_code}")
            return min(risk, 30), reasons

        soup = BeautifulSoup(res.text, "html.parser")
        text = soup.get_text().lower()

        # Scam keyword check
        found_keywords = [kw for kw in SCAM_KEYWORDS if kw in text]
        if found_keywords:
            risk += min(len(found_keywords) * 3, 15)
            reasons.append(f"Suspicious keywords found on website: {found_keywords}")

        # Location check
        if location_name and location_name.lower() not in text:
            risk += 5
            reasons.append(f"Location '{location_name}' not mentioned on website")

    except Exception as e:
        risk += 10
        reasons.append(f"Error scraping {url}: {e}")

    return min(risk, 30), reasons
