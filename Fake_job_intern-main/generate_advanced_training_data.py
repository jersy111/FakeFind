import pandas as pd
import random
import os

def generate_advanced_training_data(output_file="ml_training_data.csv", num_samples=100):
    data = []
    
    fake_keywords = ["guaranteed", "no experience required", "act now", "limited spots", "wire transfer", "upfront fee"]
    vague_roles = ["Data Entry Representative", "Remote Worker", "Package Handler", "Online Ad Poster"]
    fake_contacts = ["recruiter@gmail.com", "hr-dept-2023@yahoo.com", "jobs@suspicious-domain.xyz"]

    real_keywords = ["comprehensive benefits", "years of experience", "bachelor\'s degree", "agile methodology", "cross-functional"]
    specific_roles = ["Senior Software Engineer", "Marketing Manager", "Financial Analyst", "Registered Nurse", "Intern"]
    real_contacts = ["careers@ibm.com", "jobs@google.com", "recruiting@hospital.org"]

    for _ in range(num_samples):
        is_fake = random.choice([True, False])
        
        if is_fake:
            role = random.choice(vague_roles)
            kw1, kw2 = random.sample(fake_keywords, 2)
            contact = random.choice(fake_contacts)
            
            # Treat these orgs as known fake senders dynamically
            fake_orgs = ["NeoDocto", "Oasis Infobyte", "CodSoft", "Prodigy InfoTech"]
            org = random.choice(fake_orgs)
            
            if random.random() > 0.5:
                text = f"INTERNSHIP OFFER LETTER This is to certify that candidate is selected for 1 month internship with {org}. {org} demands a registration fee."
            else:
                text = f"Hiring immediately for {role} at {org}! {kw1.title()}, {kw2}. Start tomorrow. Email {contact} to secure your spot."
                
            risk_score = random.randint(70, 100)
            label = "fake"
        else:
            role = random.choice(specific_roles)
            kw1, kw2 = random.sample(real_keywords, 2)
            contact = random.choice(real_contacts)
            
            org = random.choice(["StartupTN", "Google", "Microsoft", "TCS"])
            
            if random.random() > 0.5:
                text = f"INTERNSHIP CERTIFICATE This is to certify that candidate successfully completed her internship from 22.01.2025 to 05.02.2025 with {org}. During her tenure we found her active and competent. We wish her great success in all of her future endeavours. {org}"
            else:
                text = f"We are seeking a {role} to join our team. Requirements include {kw1} and {kw2}. Please send your resume to {contact}."
            
            risk_score = random.randint(0, 30)
            label = "real"
            
        data.append({
            "text": text,
            "content_risk": risk_score if is_fake else 0,
            "company_risk": risk_score if is_fake else 0,
            "domain_risk": risk_score if is_fake else 0,
            "email_risk": risk_score if is_fake else 0,
            "location_risk": 0,
            "image_risk": 0,
            "final_score": risk_score,
            "label": label
        })
        
    df = pd.DataFrame(data)
    # Don't overwrite existing user data completely, append or just generate strictly this and we'll concat later.
    # Actually user wants to train ML based on this. We can just append to the existing CSV instead of overwriting.
    if os.path.exists(output_file):
        existing_df = pd.read_csv(output_file)
        if "label" not in existing_df.columns:
            existing_df["label"] = existing_df["risk_score"].apply(lambda s: "fake" if s >= 50 else "real")
        df = pd.concat([existing_df, df], ignore_index=True)
    df.to_csv(output_file, index=False)
    print(f"Generated {num_samples} advanced training samples to {output_file}")

if __name__ == "__main__":
    generate_advanced_training_data()
