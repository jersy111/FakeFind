# FakeFind API: Advanced Job Scam Detection System

**FakeFind** is a fully automated, AI-driven pipeline designed to ingest job offer images (like offer letters or certificates) and rigorously evaluate them across 7 distinct dimensions to determine their authenticity. 

## 1. What This Project Can Do
- **End-to-End Image Processing:** Users can upload a photo of a job offer. The system reads the text from the image, extracts entities (Emails, URLs, Companies, Locations, Phones), analyzes them concurrently, and returns a detailed JSON Knowledge Graph with a final AI verdict (e.g., "FAKE" or "LIKELY REAL").
- **Dynamic Risk Aggregation:** It calculates a final Risk Score (0-100) based on weighted penalties from 7 different sub-agents.
- **Self-Improving ML Knowledge Base:** Every processed document is scored and appended to a persistent `ml_training_data.csv` database. The internal Machine Learning model can be retrained at the click of a button to dynamically learn new scam keywords based on the latest trends.

---

## 2. What The AI Agents Can Do
The core of FakeFind is a massive orchestrated pipeline of 6 specialized AI Agents:

1. **Image Authenticity Forensics Agent**: Analyzes the raw image file for digital forgery. It uses OpenCV to run Error Level Analysis (ELA) to detect copy/pasted pixels (like manipulated signatures) and checks for extreme blurring used to hide artifacts.
2. **Deep NLP Content Analysis Agent**: Reads the OCR text and flags anomalies. It detects excessive punctuation/capitalization, flags unrealistic salary claims (e.g., "Rs 50000 per day"), and identifies high-pressure psychological phrasing ("act now", "urgent"). 
3. **Company Impersonation Agent**: Extracts the company name from the text and cross-references it against the contact emails provided. If the text says "Infosys" but asks the user to email a Gmail address or a subtly misspelled domain, it triggers a severe impersonation penalty.
4. **Multi-URL Trust Scraping Agent**: Extracts *every* link found in the document. It silently visits all of them, penalizes sites missing SSL/HTTPS, and scans their HTML for corporate Trust Markers (such as "About Us", "Privacy Policy", or "Careers").
5. **Contact API Verification Agent**: Connects live to the NumVerify API to ensure phone numbers are mathematically valid and active. It also queries live DNS MX Records to ensure extracted email domains can actually receive mail, immediately outright failing known disposable domains (like Mailinator).
6. **Location Verification Agent**: Uses geolocation APIs (via Google Maps) to verify if the physical street address or city mentioned in the document actually exists in the real world.

---

## 3. What Automation This System Contains
The entire process operates *without* human intervention:

- **Entity Auto-Extraction Phase**: Once an image is uploaded, the system automatically uses EasyOCR to pull the text, applies complex Regular Expressions to pull out URLs, Phones, Dates, and bare Domains, and cascades them to the relevant agents.
- **Fallback Scraping Automation**: If a document mentions a company website but forgets to include an email or address, the Web Agent automatically visits the company website, scrapes it for a contact email and physical location, and feeds that data back into the Contact and Location agents respectively.
- **Dynamic Keyword Extraction Automation**: The Machine Learning Text Classifier automatically calculates log probabilities during training to find new words uniquely associated with scams. It writes these strictly back into `dynamic_keywords.json`, allowing the Content Agent to automatically update its NLP detection rules without developer intervention.
- **Complete Pipeline Orchestration**: The `app.py` Fast API automates the synchronous execution of all 6 agents, capping their individual risks, summing the aggregated algorithm, generating the `knowledge_graph.json`, and responding to the React Frontend in milliseconds.
