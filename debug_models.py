import google.generativeai as genai
import os
from django.conf import settings

# Temporary script to list available models
# API key is loaded from the .env file (never hardcoded)
API_KEY = os.environ.get("GEMINI_API_KEY", "")

genai.configure(api_key=API_KEY)

try:
    print("Listing available models...")
    for m in genai.list_models():
        if 'generateContent' in m.supported_generation_methods:
            print(m.name)
except Exception as e:
    print(f"Error: {e}")
