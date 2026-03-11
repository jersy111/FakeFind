from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import os
import json
import pandas as pd

from agents.ocr_agent import extract_text_from_image
from agents.content_agent import analyze_text
from agents.domain_agent import check_domain
from agents.location_agent import verify_location
from agents.web_agent import advanced_scrape_urls
from agents.contact_agent import verify_contacts
from agents.company_agent import verify_company
from agents.image_agent import analyze_image_authenticity
from agents.qr_agent import scan_qr_code
from utils.extractors import (
    extract_emails,
    extract_urls,
    extract_bare_domains,
    extract_location_from_text,
    extract_phones,
)
from models.text_classifier import predict_fake, train_model

app = FastAPI(title="Fake Job Detection API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─────────────────────────────────────────────
# File Paths
# ─────────────────────────────────────────────
KG_FILE = "knowledge_graph.json"
ML_FILE = "ml_training_data.csv"


# ─────────────────────────────────────────────
# Load Knowledge Graph
# ─────────────────────────────────────────────
if os.path.exists(KG_FILE):
    with open(KG_FILE, "r") as f:
        knowledge_graph = json.load(f)
else:
    knowledge_graph = {}


# ─────────────────────────────────────────────
# Store ML Training Data (with full dimensional scores)
# ─────────────────────────────────────────────
def store_ml_data(text: str, content_risk: float, company_risk: float, domain_risk: float, email_risk: float, location_risk: float, image_risk: float, final_score: float, ml_label: str):
    """Append a new row to the ML training CSV with all risk dimensions."""
    new_row = pd.DataFrame([{
        "text": text,
        "content_risk": content_risk,
        "company_risk": company_risk,
        "domain_risk": domain_risk,
        "email_risk": email_risk,
        "location_risk": location_risk,
        "image_risk": image_risk,
        "final_score": final_score,
        "label": ml_label
    }])
    if os.path.exists(ML_FILE):
        df = pd.read_csv(ML_FILE)
        # Ensure new columns exist for old data
        for col in ["content_risk", "company_risk", "domain_risk", "email_risk", "location_risk", "image_risk"]:
            if col not in df.columns:
                df[col] = 0
        if "label" not in df.columns:
            df["label"] = df.get("risk_score", df["final_score"]).apply(lambda s: "fake" if s >= 50 else "real")
        df = pd.concat([df, new_row], ignore_index=True)
    else:
        df = new_row
    df.to_csv(ML_FILE, index=False)


# ─────────────────────────────────────────────
# Fully Automated Agentic AI Pipeline
# ─────────────────────────────────────────────
def agent_ai_pipeline(image_path: str):
    """
    Run the full fake-job detection pipeline on a single image.
    Steps:
      1. OCR text extraction
      2. Content risk scoring (keyword analysis)
      3. Extract emails, URLs, bare domains, and location from OCR text
      4. Domain checks (WHOIS + DNS + HTTPS) for each URL
      5. Fallback web scraping to find emails/locations if none found in OCR
      6. Email MX-record validation
      7. Location verification via Google Maps (if API key set)
      8. ML classification (Naive Bayes)
      9. Final risk aggregation (capped at 100)
     10. Data storage: knowledge_graph.json + ml_training_data.csv
    """

    # ── 1. Image Authenticity ───────────────────────────────────────────────
    image_risk, reasons_image = analyze_image_authenticity(image_path)
    print(f"[Pipeline] Image Authenticity risk: {image_risk}")

    # ── 1.5 QR Scanner ──────────────────────────────────────────────────────
    qr_reduction, reasons_qr, qr_data = scan_qr_code(image_path)
    print(f"[Pipeline] QR scanning reduction: {qr_reduction}")
    if qr_data:
        # If QR data is a URL, add it to all_urls
        pass # Will do after extraction to avoid circular deps or logic issues

    # ── 2. OCR ──────────────────────────────────────────────────────────────
    print(f"[Pipeline] OCR extraction from: {image_path}")
    text = extract_text_from_image(image_path)
    print(f"[Pipeline] OCR text (truncated): {text[:200]}")

    # ── 3. Content Risk (Deep NLP) ──────────────────────────────────────────
    content_risk, reasons_content = analyze_text(text)
    print(f"[Pipeline] Content risk: {content_risk}")

    # ── 3. Extract Emails, URLs, Locations from OCR Text ────────────────────
    emails = extract_emails(text)
    phones = extract_phones(text)
    urls = extract_urls(text)
    bare_domain_urls = extract_bare_domains(text)
    all_urls = list(set(urls + bare_domain_urls))

    location_name = extract_location_from_text(text)
    
    # Merge QR URL if found
    if qr_data and (qr_data.startswith("http://") or qr_data.startswith("https://")):
        all_urls.append(qr_data)
        all_urls = list(set(all_urls))

    print(f"[Pipeline] Emails: {emails} | URLs: {all_urls} | Location: {location_name}")

    # ── 4. Company Verification ──────────────────────────────────────────────
    company_risk, reasons_company, extracted_org = verify_company(text, emails, all_urls)
    print(f"[Pipeline] Company risk: {company_risk} for '{extracted_org}'")

    # ── 5. Domain & Web Scraping Checks ──────────────────────────────────────
    domain_risk = 0
    reasons_domain = []

    # New Unified Scraping Agent
    if all_urls:
        needs_missing_info = not emails or location_name == "Not Found"
        scrape_risk, scrape_reasons, s_emails, s_locs = advanced_scrape_urls(all_urls, search_for_missing_info=needs_missing_info)
        domain_risk += scrape_risk
        reasons_domain.extend(scrape_reasons)
        
        # Fallback missing data
        if not emails and s_emails:
            emails = list(set(s_emails))
            reasons_domain.append(f"Fallback: emails found via web scraping: {emails}")
            
        if location_name == "Not Found" and s_locs:
            location_name = s_locs[0]
            reasons_domain.append(f"Fallback: location found via web scraping: {location_name}")

    for url in all_urls:
        # WHOIS + DNS check (uses check_domain)
        d_risk, d_reasons = check_domain(url)
        domain_risk += d_risk
        reasons_domain.extend(d_reasons)

    if not location_name:
        location_name = "Not Found"

    # ── 7. Contact Verification (Email & Phone) ──────────────────────────────
    contact_risk, reasons_contact = verify_contacts(emails, phones, text, extracted_org=extracted_org)
    # Keeping the variable name 'email_risk' for frontend compatibility
    email_risk = contact_risk
    print(f"[Pipeline] Contact risk: {email_risk}")

    # ── 8. Location Verification ─────────────────────────────────────────────
    if location_name != "Not Found":
        loc_risk, reasons_loc, verified_loc = verify_location(location_name)
        location_name = verified_loc
    else:
        loc_risk, reasons_loc = 0, ["No location detected in image or website"]
        
    print(f"[Pipeline] Location risk: {loc_risk} for '{location_name}'")

    # ── 9. ML Prediction ─────────────────────────────────────────────────────
    ml_label = predict_fake(text)
    ml_risk = 50 if ml_label == "fake" else 0
    print(f"[Pipeline] ML prediction: {ml_label} (risk: {ml_risk})")

    # ── 10. Final Risk Aggregation ─────────────────────────────────────────────
    domain_risk = min(domain_risk, 60)   # cap domain risk
    initial_score = content_risk + company_risk + domain_risk + email_risk + loc_risk + ml_risk + image_risk
    final_score = max(0, min(initial_score - qr_reduction, 100))
    print(f"[Pipeline] Final score: {final_score}")

    # ── 10. Data Storage ──────────────────────────────────────────────────────
    job_id = str(len(knowledge_graph) + 1)
    knowledge_graph[job_id] = {
        "image": image_path,
        "text": text,
        "emails": list(set(emails)),
        "urls": all_urls,
        "location": location_name,
        "company": extracted_org,
        "image_risk": image_risk,
        "content_risk": content_risk,
        "company_risk": company_risk,
        "domain_risk": domain_risk,
        "email_risk": email_risk,
        "location_risk": loc_risk,
        "ml_label": ml_label,
        "ml_risk": ml_risk,
        "qr_data": qr_data,
        "final_score": final_score,
        "verdict": "FAKE" if final_score >= 50 else "LIKELY REAL",
        "reasons": reasons_qr + reasons_image + reasons_content + reasons_company + reasons_domain + reasons_contact + reasons_loc,
    }
    with open(KG_FILE, "w") as f:
        json.dump(knowledge_graph, f, indent=2)

    store_ml_data(text, content_risk, company_risk, domain_risk, email_risk, loc_risk, image_risk, final_score, ml_label)

    return knowledge_graph[job_id]


# ─────────────────────────────────────────────
# API Endpoint
# ─────────────────────────────────────────────
@app.post("/upload-multiple/")
async def upload_multiple_files(files: list[UploadFile] = File(...)):
    results = []
    os.makedirs("temp", exist_ok=True)

    for file in files:
        temp_path = f"temp/{file.filename}"
        with open(temp_path, "wb") as f:
            content = await file.read()
            f.write(content)

        try:
            res = agent_ai_pipeline(temp_path)
            res["filename"] = file.filename
            results.append(res)
        except Exception as e:
            import traceback
            error_details = traceback.format_exc()
            print(f"[ERROR] Processing {file.filename}:\n{error_details}")
            results.append({
                "filename": file.filename,
                "error": str(e),
                "traceback": error_details,
            })

    return {"results": results}


@app.get("/training-data")
def get_training_data():
    """Returns the current ML training data as JSON for a table view."""
    if not os.path.exists(ML_FILE):
        return {"data": []}
    df = pd.read_csv(ML_FILE)
    # Fill NaN so JSON serialization doesn't break
    df = df.fillna("")
    return {"data": df.to_dict(orient="records")}


@app.post("/train")
def trigger_retrain():
    """Manually triggers retraining the ML model with the current CSV."""
    try:
        train_model()
        return {"status": "success", "message": "ML Model successfully retrained with dynamic keywords extracted!"}
    except Exception as e:
        import traceback
        return {"status": "error", "message": str(e), "traceback": traceback.format_exc()}


@app.get("/")
def root():
    return {
        "status": "running",
        "description": "Fake Job Detection API",
        "endpoint": "POST /upload-multiple/ — Upload one or more job poster images",
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
