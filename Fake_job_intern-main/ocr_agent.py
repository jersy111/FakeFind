import easyocr

reader = easyocr.Reader(['en'], gpu=False)

def extract_text_from_image(image_path: str):
    results = reader.readtext(image_path)
    text = " ".join([res[1] for res in results])
    return text
