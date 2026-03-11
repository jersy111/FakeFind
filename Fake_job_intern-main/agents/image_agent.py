import cv2
import numpy as np
import os
from typing import Tuple, List

def analyze_image_authenticity(image_path: str) -> Tuple[int, List[str]]:
    """
    Analyzes an image for potential digital manipulation using Error Level Analysis (ELA)
    and checks for suspiciously low quality.
    """
    risk = 0
    reasons = []
    
    try:
        # Load image
        img = cv2.imread(image_path)
        if img is None:
            return 10, ["Could not load image for authenticity check."]
            
        # 1. Error Level Analysis (ELA)
        # Save temporary compressed version to compare against original
        temp_quality_path = image_path + "_ela_temp.jpg"
        cv2.imwrite(temp_quality_path, img, [cv2.IMWRITE_JPEG_QUALITY, 90])
        
        # Reload compressed
        compressed_img = cv2.imread(temp_quality_path)
        
        if os.path.exists(temp_quality_path):
            os.remove(temp_quality_path)
            
        if compressed_img is not None:
            # Calculate absolute difference
            diff = cv2.absdiff(img, compressed_img)
            
            max_diff = np.max(diff)
            mean_diff = np.mean(diff)
            
            # Normal artifacts have uniform diffs. Localized manipulation creating stark contrasts
            # causes high max diff relative to the rest of the image.
            # ELA isn't perfect, but a max diff > 60 with a moderate mean suggests pasted text/logos
            if max_diff > 60 and mean_diff > 1.0:
                risk += 35
                reasons.append(f"Image Forensics (ELA): Detected high probability of localized digital manipulation/pasted text.")
            else:
                reasons.append("Image Forensics (ELA): Passed baseline manipulation checks.")
        
        # 2. Basic Noise / Blur detection
        # Scammers often heavily compress images to hide cloning/pasting flaws
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        if laplacian_var < 50:
            risk += 15
            reasons.append(f"Image Forensics: Image is suspiciously blurry/low-quality, potentially obscuring artifacts.")
            
    except Exception as e:
        reasons.append(f"Image Authenticity Check skipped (Exception: {str(e)[:50]}).")
        
    return min(risk, 50), reasons
