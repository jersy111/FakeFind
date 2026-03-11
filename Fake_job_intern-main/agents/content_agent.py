import json
import os
import re

def load_dynamic_keywords():
    try:
        path = "models/dynamic_keywords.json"
        if os.path.exists(path):
            with open(path, "r") as f:
                return json.load(f)
    except Exception:
        pass
    return ["guaranteed", "urgent", "spots", "fee", "registration"]

# Hand-crafted psychological pressure phrases
PRESSURE_PHRASES = [
    r"\burgent(ly)?\b", r"\bact\s+now\b", r"\bhiring\s+immediately\b", 
    r"\bapply\s+now\b", r"\blimited\s+spots\b", r"\bhurry\b", r"\blast\s+chance\b"
]

def analyze_text(text):
    risk_score = 0
    reasons = []
    text_lower = text.lower()

    # 1. Evaluate NLP Punctuation / Grammar Abnormalities
    # Overuse of exclamation or question marks
    if re.search(r"[!]{2,}", text) or re.search(r"[\?]{2,}", text):
        risk_score += 10
        reasons.append("NLP Anomaly: Excessive exclamation/question marks detected.")
        
    # Overuse of ALL CAPS words (excluding valid acronyms)
    # Find words with 4+ uppercase letters
    caps_words = re.findall(r"\b[A-Z]{4,}\b", text)
    # Filter out typical acronyms maybe
    exclude_acronyms = {"GSTIN", "CIN", "HTML", "HTTP", "HTTPS"}
    caps_words = [w for w in caps_words if w not in exclude_acronyms]
    
    if len(caps_words) > 4:
        risk_score += 10
        reasons.append(f"NLP Anomaly: Excessive capitalization used for emphasis ({', '.join(caps_words[:3])}...).")

    # 2. Unrealistic Salary Claims
    # e.g., "earning lakhs/crores", "Rs 50000 per day"
    if re.search(r"\blakhs?\b|\bcrores?\b", text_lower):
        risk_score += 20
        reasons.append("NLP Anomaly: Mentions unrealistic/vague salary scales (lakhs/crores) instead of precise CTC.")
    elif re.search(r"(?:rs|inr|\$|\u20b9)\s*\d{4,}\s+(?:per|a)\s+(?:day|week)", text_lower):
        risk_score += 30
        reasons.append("NLP Anomaly: Unrealistic daily/weekly salary promised.")

    # 3. Psychological Pressure Phrases
    for pattern in PRESSURE_PHRASES:
        match = re.search(pattern, text_lower)
        if match:
            risk_score += 15
            reasons.append(f"Psychological Pressure phrasing detected: '{match.group(0)}'")

    # 4. Dynamic ML Keywords
    dynamic_keywords = load_dynamic_keywords()
    for kw in dynamic_keywords:
        if re.search(r'\b' + re.escape(kw.lower()) + r'\b', text_lower):
            risk_score += 5  # Smaller weight for automated words
            reasons.append(f"ML Keyword structure: '{kw}'")

    # Cap content risk at 60 so ML and domain play their part
    return min(risk_score, 60), reasons

def analyze_multiple_texts(texts):
    total_risk = 0
    all_reasons = []
    for t in texts:
        r, reasons = analyze_text(t)
        total_risk += r
        all_reasons.extend(reasons)
    return min(total_risk, 60), all_reasons
