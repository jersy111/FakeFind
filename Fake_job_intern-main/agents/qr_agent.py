import cv2
import numpy as np
from typing import Tuple, List, Optional

def scan_qr_code(image_path: str) -> Tuple[int, List[str], Optional[str]]:
    """
    Scans an image for QR codes and extracts the data.
    Returns: (risk_reduction, reasons, qr_data)
    """
    risk_reduction = 0
    reasons = []
    qr_data = None

    try:
        img = cv2.imread(image_path)
        if img is None:
            return 0, ["QR Agent: Could not load image."], None

        detector = cv2.QRCodeDetector()
        data, bbox, straight_qrcode = detector.detectAndDecode(img)

        if data:
            qr_data = data
            risk_reduction = 20  # Having a valid QR code is a good sign
            reasons.append(f"QR Check: Found valid QR code with data: {data[:50]}...")
            
            # Simple check if it looks like a verification link
            if "verify" in data.lower() or "credly" in data.lower() or "ibm" in data.lower():
                risk_reduction += 10
                reasons.append("QR Check: QR code appears to be a legitimate verification link.")
        else:
            reasons.append("QR Check: No QR code detected in the document.")

    except Exception as e:
        reasons.append(f"QR Check failed to run: {str(e)}")

    return risk_reduction, reasons, qr_data
