import re
import requests
import dns.resolver

DISPOSABLE_DOMAINS = {
    "mailinator.com", "yopmail.com", "guerrillamail.com", "10minutemail.com", 
    "temp-mail.org", "tempmail.com", "throwawaymail.com", "nada.ltd"
}

NUMVERIFY_API_KEY = "408e61a8449808dc3254ebc974c45c96"

def verify_contacts(emails: list, phones: list, text: str, extracted_org: str = None):
    risk = 0
    reasons = []

    # 1. Email Checks
    for email in set(emails):
        domain = email.split('@')[-1].lower()
        
        # Disposable Check
        if domain in DISPOSABLE_DOMAINS:
            risk += 40
            reasons.append(f"Email {email} uses a disposable domain.")
        
        # MX Record Check
        try:
            answers = dns.resolver.resolve(domain, 'MX')
            reasons.append(f"Email {email} has valid MX records.")
        except Exception as e:
            risk += 30
            reasons.append(f"Email {email} domain has NO MX records (invalid).")

        # Impersonation Check
        if extracted_org and domain in ["gmail.com", "yahoo.com", "hotmail.com", "outlook.com"]:
            org_lower = extracted_org.lower().replace(" ", "")
            if len(org_lower) > 2 and org_lower in email.split('@')[0].lower():
                risk += 50
                reasons.append(f"Email {email} is impersonating {extracted_org} using a free provider.")
            else:
                risk += 15
                reasons.append(f"Free email provider used ({domain}) instead of corporate domain.")

    if not emails and not phones:
        risk += 10
        reasons.append("No contact emails or phone numbers found.")

    # 2. Phone Checks
    for phone in set(phones):
        clean_phone = re.sub(r'[^\d+]', '', phone)
        # Indian local numbers usually don't have country code in text, add +91 if length is 10
        if len(clean_phone) == 10 and not clean_phone.startswith('+'):
            clean_phone = "+91" + clean_phone
        elif not clean_phone.startswith('+'):
            clean_phone = "+" + clean_phone

        try:
            url = f"http://apilayer.net/api/validate?access_key={NUMVERIFY_API_KEY}&number={clean_phone}"
            res = requests.get(url, timeout=5)
            data = res.json()
            if data.get("valid") is False:
                risk += 30
                reasons.append(f"Phone number {phone} is formally INVALID.")
            elif data.get("valid"):
                carrier = data.get('carrier', 'Unknown')
                line_type = data.get('line_type', 'Unknown')
                reasons.append(f"Phone number {phone} verified: {carrier} ({line_type}).")
            else:
                reasons.append(f"Phone verification failed: {data.get('error', {}).get('info', 'Unknown error')}")
        except Exception as e:
            reasons.append(f"Could not verify phone number {phone} via API.")

    return min(risk, 100), reasons
