import re
from typing import Tuple, List

# Common Indian & Global company suffixes for regex extraction
COMPANY_SUFFIXES = [
    r"Private Limited", r"Pvt\.?\s*Ltd\.?", r"Limited", r"Ltd\.?", 
    r"Inc\.?", r"Corporation", r"Corp\.?", r"LLC", r"Solutions", r"Technologies",
    r"Infotech", r"Services"
]

# Hardcoded well-known orgs for this specific project context
KNOWN_ORGS = [
    "StartupTN", "NeoDocto", "Oasis Infobyte", "CodSoft", "Prodigy InfoTech", 
    "Google", "Microsoft", "TCS", "Infosys", "Wipro", "Cognizant", "IBM"
]

def extract_company_name(text: str) -> str:
    """Attempt to extract the company name using heuristics and known lists."""
    # 1. Check known orgs first
    for org in KNOWN_ORGS:
        if re.search(r'\b' + re.escape(org) + r'\b', text, re.IGNORECASE):
            return org

    # 2. Check for suffixes
    for suffix in COMPANY_SUFFIXES:
        # Match 1 to 3 Title Cased words before the suffix
        pattern = r"([A-Z][a-z0-9&]*\s+){1,3}" + suffix
        match = re.search(pattern, text)
        if match:
            return match.group(0).strip()
    
    return None

def verify_company(text: str, emails: list, urls: list) -> Tuple[int, List[str], str]:
    """
    Simulates checking the company on Glassdoor/LinkedIn and registry databases.
    Crucially evaluates email domain mismatches.
    """
    risk = 0
    reasons = []
    
    company_name = extract_company_name(text)
    
    if not company_name:
        return 15, ["No clear company name detected in text."], None
        
    reasons.append(f"Detected Company: {company_name}")
    
    # Normalize company name for comparison
    company_lower = company_name.lower().replace(" ", "")
    for strip_term in ["privatelimited", "pvtltd", "limited", "ltd", "inc", "corporation", "corp", "llc"]:
        if company_lower.endswith(strip_term):
            company_lower = company_lower[:-len(strip_term)]

    # Check domain impersonation against emails
    if emails:
        for email in emails:
            domain = email.split('@')[-1].lower()
            # If the domain is a free provider, contact_agent already penalizes it if there's an impersonation attempt.
            # But if it's a CUSTOM domain, it MUST match the company roughly.
            if domain not in ["gmail.com", "yahoo.com", "hotmail.com", "outlook.com", "icloud.com"]:
                domain_name = domain.split('.')[0]
                
                # Check for mismatch logic
                if len(company_lower) > 3 and company_lower not in domain_name and domain_name not in company_lower:
                    risk += 40
                    reasons.append(f"Serious Warning: Company '{company_name}' name does NOT match the professional email domain '{domain}'. This is a classic impersonation sign.")
                else:
                    reasons.append(f"Company name aligns with email domain '{domain}'.")

    # Simulate Registration checks (GST/CIN) based on Indian context
    if re.search(r'\bGSTIN\b|\bCIN\b', text, re.IGNORECASE):
        reasons.append("Found official corporate registration reference (CIN/GST).")
    else:
        risk += 10
        reasons.append("No official corporate registration numbers (CIN/GST) found in text.")

    return min(risk, 60), reasons, company_name
