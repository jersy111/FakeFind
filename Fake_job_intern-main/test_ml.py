from models.text_classifier import predict_fake

text = "INTERNSHIP CERTIFICATE This is to certify that Fanny Prajeetha successfully completed her internship from 22.01.2025 to 05.02.2025 with StartupTN. During her tenure we found her active and competent."
print(predict_fake(text))

text2 = "Hiring immediately for Remote Worker! Guaranteed, Upfront Fee. Start tomorrow. Email recruiter@gmail.com to secure your spot."
print(predict_fake(text2))
