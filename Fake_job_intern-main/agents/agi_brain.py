import re
import os
import json
import pandas as pd
from agents.ocr_agent import extract_text_from_image
from agents.content_agent import analyze_text
from utils.whois_lookup import validate_email, validate_domain
from utils.scraper import scrape_website
from agents.location_agent import verify_location
from models.text_classifier import predict_fake

KG_FILE = "knowledge_graph.json"
ML_FILE = "ml_training_data.csv"

# Load knowledge graph
if os.path.exists(KG_FILE):
    with open(KG_FILE, "r") as f:
        knowledge_graph = json.load(f)
else:
    knowledge_graph = {}

# -----------------------
# Helper: extract emails and URLs from OCR
# -----------------------
def extract_emails_urls(text):
    emails = re.findall(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b", text)
    urls = re.findall(r"(https?://[^\s]+)", text)
    return emails, urls

# -----------------------
# Main Agent AI pipeline
# -----------------------
def agent_ai_pipeline(image_path, location_name=None):
    # 1️⃣ OCR
    text = extract_text_from_image(image_path)
    
    # 2️⃣ Content risk
    content_risk, reasons_content = analyze_text(text)
    
    # 3️⃣ Extract emails/URLs
    emails, urls = extract_emails_urls(text)
    
    # 4️⃣ Domain & Email validation
    domain_risk = 0
    email_risk = 0
    reasons_domain = []
    reasons_email = []
    
    for url in urls:
        risk, reason = scrape_website(url)
        domain_risk += risk
        reasons_domain.extend(reason)
    
    for email in emails:
        valid, msg = validate_email(email)
        if not valid:
            email_risk += 30
        reasons_email.append(f"{email}: {msg}")
    
    # 5️⃣ Location verification
    loc_risk, reasons_loc = verify_location(location_name) if location_name else (0, ["No location provided"])
    
    # 6️⃣ ML prediction
    ml_label = predict_fake(text)
    ml_risk = 50 if ml_label == "fake" else 0
    
    # 7️⃣ Final risk aggregation
    risks = [content_risk, domain_risk, email_risk, loc_risk, ml_risk]
    final_score = min(sum(risks), 100)
    
    # 8️⃣ Store in knowledge graph
    job_id = str(len(knowledge_graph) + 1)
    knowledge_graph[job_id] = {
        "text": text,
        "emails": emails,
        "urls": urls,
        "content_risk": content_risk,
        "domain_risk": domain_risk,
        "email_risk": email_risk,
        "location_risk": loc_risk,
        "ml_label": ml_label,
        "ml_risk": ml_risk,
        "final_score": final_score,
        "reasons": reasons_content + reasons_domain + reasons_email + reasons_loc
    }
    with open(KG_FILE, "w") as f:
        json.dump(knowledge_graph, f, indent=2)
    
    # 9️⃣ Update ML CSV
    store_ml_data(text, ml_risk)
    
    return knowledge_graph[job_id]

# -----------------------
# Store ML data for retraining
# -----------------------
def store_ml_data(text, risk_score):
    if os.path.exists(ML_FILE):
        df = pd.read_csv(ML_FILE)
        df = pd.concat([df, pd.DataFrame({"text":[text], "risk_score":[risk_score]})], ignore_index=True)
    else:
        df = pd.DataFrame({"text":[text], "risk_score":[risk_score]})
    df.to_csv(ML_FILE, index=False)
