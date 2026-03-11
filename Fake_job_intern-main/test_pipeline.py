import sys
import os

from app import agent_ai_pipeline

if __name__ == "__main__":
    try:
        res = agent_ai_pipeline("dummy_image.jpg")
        print(res)
    except Exception as e:
        import traceback
        traceback.print_exc()
