import os
import django
import time

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'DailyDrill.settings')
django.setup()

from core.utils.ai_helper import generate_quiz_questions

def debug():
    print("--- 🚀 AI Robustness Diagnostic ---")
    topic = "Cloud Computing Basics"
    print(f"Testing generation for: {topic}")
    
    start_time = time.time()
    try:
        # We try to generate 5 questions
        results = generate_quiz_questions(topic, count=5)
        duration = time.time() - start_time
        
        print(f"\nDiagnostic finished in {duration:.2f}s")
        print(f"Results type: {type(results)}")
        
        if results and isinstance(results, list):
            print(f"✅ SUCCESS: Generated {len(results)} questions.")
            print("-" * 30)
            print(f"Q1: {results[0]['question']}")
            print(f"Options: {results[0]['options']}")
            print(f"Answer: {results[0]['answer']}")
            print("-" * 30)
        else:
            print("❌ FAILURE: Results is empty or invalid format.")
            print(f"Returned value: {results}")

    except Exception as e:
        print(f"💥 CRITICAL ERROR: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    debug()
