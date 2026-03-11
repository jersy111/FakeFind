# agents/ocr_agent.py
import easyocr

reader = easyocr.Reader(['en'])

def extract_text_from_image(image_path):
    """
    Extract text from an image using OCR.
    """
    results = reader.readtext(image_path, detail=0, paragraph=True)
    text = " ".join(results)
    return text
