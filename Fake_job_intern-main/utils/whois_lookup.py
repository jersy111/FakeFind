# utils/whois_lookup.py
import whois
import dns.resolver
from agents.domain_agent import extract_valid_domain

def validate_domain(domain):
    """
    Check if domain exists via WHOIS.
    """
    clean_domain = extract_valid_domain(domain)
    try:
        w = whois.whois(clean_domain)
        return bool(w.domain_name), "Domain exists" if w.domain_name else "Domain not found"
    except Exception as e:
        return False, f"Invalid domain: {str(e)}"

def validate_email(email):
    """
    Check if email has a valid MX record.
    """
    domain = email.split('@')[-1]
    clean_domain = extract_valid_domain(domain)
    try:
        answers = dns.resolver.resolve(clean_domain, 'MX')
        return True, f"Email domain {clean_domain} has MX records"
    except Exception as e:
        return False, f"Email domain {clean_domain} is invalid: {str(e)}"
