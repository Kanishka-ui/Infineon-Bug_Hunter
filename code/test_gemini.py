"""Quick test to verify Gemini API is working."""
import os
import sys
sys.path.insert(0, os.path.dirname(__file__))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), ".env"))

import google.generativeai as genai

api_key = os.getenv("GEMINI_API_KEY", "")
if not api_key:
    print("ERROR: GEMINI_API_KEY not found in .env")
    sys.exit(1)

print(f"API Key loaded: {api_key[:10]}...")
genai.configure(api_key=api_key)

try:
    model = genai.GenerativeModel("gemini-2.0-flash")
    response = model.generate_content("Say 'Hello, Bug Hunter!' and nothing else.")
    print(f"Gemini Response: {response.text}")
    print("Gemini API test: PASSED")
except Exception as e:
    print(f"Gemini API test: FAILED - {e}")
    sys.exit(1)
