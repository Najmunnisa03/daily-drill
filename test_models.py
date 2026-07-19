import os
import google.generativeai as genai
from django.conf import settings
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'DailyDrill.settings')
django.setup()

def test_models():
    api_key = getattr(settings, 'PF_GEMINI_API_KEY', None)
    print(f"Key: {api_key[:10]}...")
    genai.configure(api_key=api_key)
    
    models_to_test = ['gemini-1.5-flash', 'gemini-1.5-pro', 'gemini-pro']
    
    for name in models_to_test:
        print(f"\nTesting model: {name}")
        try:
            model = genai.GenerativeModel(name)
            response = model.generate_content("Say 'OK' if you work.")
            print(f"Result: {response.text.strip()}")
        except Exception as e:
            print(f"Error: {e}")

if __name__ == "__main__":
    test_models()
