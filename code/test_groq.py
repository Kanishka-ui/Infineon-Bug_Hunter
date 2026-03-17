"""Quick test to verify Groq API is working."""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

from groq import Groq

api_key = os.getenv("GROK_API_KEY", "")
if not api_key:
    print("ERROR: GROK_API_KEY not found in .env")
    sys.exit(1)

print(f"API Key loaded: {api_key[:10]}...")

client = Groq(api_key=api_key)

try:
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": "You are a helpful assistant."},
            {"role": "user", "content": "Say 'Hello, Bug Hunter!' and nothing else."}
        ],
        temperature=0.1,
        max_tokens=50,
    )
    print(f"Groq Response: {response.choices[0].message.content}")
    print("Groq API test: PASSED")
except Exception as e:
    print(f"Groq API test: FAILED - {e}")
    sys.exit(1)
