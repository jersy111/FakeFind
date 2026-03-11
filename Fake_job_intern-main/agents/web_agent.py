import requests
from bs4 import BeautifulSoup
import re
from typing import Tuple, List

TRUST_MARKERS = ["about us", "careers", "contact us", "privacy policy", "terms of service", "our team"]

def advanced_scrape_urls(urls: List[str], search_for_missing_info: bool = False) -> Tuple[int, List[str], List[str], List[str]]:
    """
    Scrapes a list of URLs for trust signals, SSL verification, and optionally extracts missing emails/locations.
    Returns: (total_risk, reasons, scraped_emails, scraped_locations)
    """
    total_risk = 0
    reasons = []
    scraped_emails = set()
    scraped_locations = set()

    for url in urls:
        risk = 0
        
        # Check SSL
        if not url.startswith("https://"):
            risk += 20
            reasons.append(f"Security Risk: URL does not use HTTPS framework ({url}).")
            
        # Ensure schema for request
        fetch_url = url if url.startswith('http') else f"https://{url}"
        
        try:
            res = requests.get(fetch_url, timeout=10, headers={"User-Agent": "Mozilla/5.0"})
            if res.status_code != 200:
                risk += 15
                reasons.append(f"Website unreachable or returned error {res.status_code}: {url}")
                total_risk += risk
                continue

            soup = BeautifulSoup(res.text, "html.parser")
            text = soup.get_text().lower()

            # Trust Markers Check
            found_trust_markers = [marker for marker in TRUST_MARKERS if marker in text]
            if not found_trust_markers:
                risk += 30
                reasons.append(f"No corporate trust markers (About Us, Careers, etc.) found on {url}.")
            elif len(found_trust_markers) < 2:
                risk += 15
                reasons.append(f"Weak trust presence on {url} (only found {found_trust_markers}).")
            else:
                reasons.append(f"Strong trust presence on {url} ({', '.join(found_trust_markers)}).")

            # Missing info scraper
            if search_for_missing_info:
                plain_text = soup.get_text()
                emails = re.findall(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', plain_text)
                scraped_emails.update(emails)
                
                address_patterns = [
                    r'\b\d{1,5}\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Lane|Ln|Drive|Dr|Court|Ct|Circle|Cir|Way)\b',
                    r'\b(?:P\.?O\.?\s*Box)\s+\d+\b',
                    r'\b[A-Z][a-z]+(?:,?\s[A-Z][a-z]+)?,\s*[A-Z]{2}\s*\d{5}\b'
                ]
                for pattern in address_patterns:
                    locs = re.findall(pattern, plain_text)
                    if locs:
                        scraped_locations.update(locs)

        except Exception as e:
            risk += 20
            reasons.append(f"Error scraping {url}: Site may be blocking bots or offline.")

        total_risk += risk

    return min(total_risk, 60), reasons, list(scraped_emails), list(scraped_locations)
