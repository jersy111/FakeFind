import re

SCAM_KEYWORDS = ["urgent", "apply now", "work from home", "transfer money", "limited seats"]

def analyze_text(text: str):
    risk = 0
    reasons = []

    # 1️⃣ Scam keywords
    for kw in SCAM_KEYWORDS:
        if kw.lower() in text.lower():
            risk += 0.2
            reasons.append(f"Keyword detected: {kw}")

    # 2️⃣ Emails
    emails = re.findall(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+", text)
    if not emails:
        risk += 0.2
        reasons.append("No email found")

    # 3️⃣ Phone numbers
    phones = re.findall(r"\+?\d[\d -]{8,12}\d", text)
    if not phones:
        risk += 0.2
        reasons.append("No phone number found")

    # 4️⃣ Short text
    if len(text.split()) < 10:
        risk += 0.2
        reasons.append("Text too short or incomplete")

    return min(risk, 1.0), reasons
