import whois
import requests
import pandas as pd
import tldextract
import socket

def extract_valid_domain(url_or_domain):
    extracted = tldextract.extract(url_or_domain)
    if extracted.domain and extracted.suffix:
        return f"{extracted.domain}.{extracted.suffix}"
    return url_or_domain

def check_domain(domain_url):
    risk = 0
    reasons = []
    
    clean_domain = extract_valid_domain(domain_url)
    
    try:
        w = whois.whois(clean_domain)
        if w.creation_date:
            creation_date = w.creation_date[0] if isinstance(w.creation_date, list) else w.creation_date
            age = (pd.Timestamp.now() - pd.Timestamp(creation_date)).days
            if age < 30:
                risk += 30
                reasons.append("Domain is very new (less than 30 days)")
    except Exception as e:
        risk += 50
        reasons.append(f"Domain WHOIS not found / invalid: {e}")

    # Check if domain even resolves
    try:
        socket.gethostbyname(clean_domain)
    except socket.gaierror:
        risk += 20
        reasons.append("Domain does not resolve to an IP")

    try:
        r = requests.get("https://" + clean_domain, timeout=5)
        if r.status_code != 200:
            risk += 20
            reasons.append(f"HTTPS returned status {r.status_code}")
    except requests.exceptions.RequestException as e:
        risk += 20
        reasons.append(f"Cannot connect to domain via HTTPS")
        
    return risk, reasons
