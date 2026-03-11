# utils/extractors.py
import re

EMAIL_REGEX = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'
URL_REGEX = r'(https?://[^\s]+)'
BARE_DOMAIN_REGEX = r'\b(?:www\.)[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b'

# Patterns for city, state/country style locations
LOCATION_PATTERNS = [
    r'\b\d{1,5}\s+[A-Za-z\s]+(?:Street|St|Avenue|Ave|Road|Rd|Boulevard|Blvd|Lane|Ln|Drive|Dr|Court|Ct|Circle|Cir|Way)\b',
    r'\b(?:P\.?O\.?\s*Box)\s+\d+\b',
    r'\b[A-Z][a-z]+(?:,?\s+[A-Z][a-z]+)?,\s*[A-Z]{2}\s*\d{5}\b',  # City, ST ZIP
    # Indian cities (common)
    r'\b(?:Mumbai|Delhi|Bangalore|Bengaluru|Hyderabad|Chennai|Kolkata|Pune|Ahmedabad|Jaipur|Lucknow|Surat|Kanpur|Nagpur|Indore|Bhopal|Coimbatore|Vadodara|Patna|Ludhiana)\b',
]


def extract_emails(text):
    return list(set(re.findall(EMAIL_REGEX, text)))


def extract_urls(text):
    return list(set(re.findall(URL_REGEX, text)))


PHONE_REGEX = r'\+?\d[\d -]{7,}\d'
def extract_phones(text):
    return list(set(re.findall(PHONE_REGEX, text)))


def extract_bare_domains(text):
    """Extract www.domain.com style domains not prefixed with http."""
    found = re.findall(BARE_DOMAIN_REGEX, text)
    return [f"https://{d}" for d in set(found)]


MONTHS_DAYS = {
    'monday', 'tuesday', 'wednesday', 'thursday', 'friday', 'saturday', 'sunday',
    'jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'sept', 'oct', 'nov', 'dec',
    'january', 'february', 'march', 'april', 'june', 'july', 'august', 'september', 'october', 'november', 'december'
}

def is_date_phrase(phrase):
    words = re.findall(r'\b[A-Za-z]+\b', phrase.lower())
    return any(word in MONTHS_DAYS for word in words)

def extract_location_from_text(text):
    """
    Use regex heuristics to find a location or city mentioned in OCR text.
    Returns the first match found that is not a date, or None.
    """
    for pattern in LOCATION_PATTERNS:
        matches = re.findall(pattern, text, re.IGNORECASE)
        for match in matches:
            clean_match = match.strip()
            if not is_date_phrase(clean_match):
                return clean_match
    return None
