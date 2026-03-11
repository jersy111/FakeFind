import sys
from utils.extractors import extract_location_from_text

text = """
Date: Thursday, September 9, 2021
Reference: 4047819225
TO WHOM IT MAY CONCERN
This is to certify that RAJ NAVIN has successfully completed 1 month internship
NeoDocto Inc. From Monday, August 2, 2021 to
Thursday, September 2, 2021.
Sincerely,
NeoDocto Services Private Limited
Ananya Gupta
"""

loc = extract_location_from_text(text)
print(f"Extracted location: {loc}")

text2 = """
Date
Saturday, December 23, 2023
Internship Offer Letter
To,
Dear Nikhil Jagtap,
"""

loc2 = extract_location_from_text(text2)
print(f"Extracted location 2: {loc2}")

text3 = """
I live in Mumbai, Maharashtra
"""
loc3 = extract_location_from_text(text3)
print(f"Extracted location 3: {loc3}")

