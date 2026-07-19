import json
import os
import random
import google.generativeai as genai
from django.conf import settings

def configure_genai():
    # Dynamic lookup to ensure we use the latest settings (e.g. after a .env or settings.py edit)
    api_key = getattr(settings, 'PF_GEMINI_API_KEY', None) or os.environ.get('GEMINI_API_KEY')
    
    # Check if key is valid (not None or empty string or placeholder)
    placeholders = ["PASTE_YOUR_API_KEY_HERE", "", None]
    if api_key and api_key.strip() not in placeholders:
        try:
            genai.configure(api_key=api_key.strip())
            return True
        except Exception as e:
            print(f"AI Configuration Error: {e}")
            return False
    return False

def get_mock_response(prompt):
    """Fallback mock responses so the app works without a key."""
    responses = [
        "That's a great question! (Demo Mode: Add API Key for real answers)",
        "Interesting concept. (Demo Mode: Add API Key for real answers)",
        "Here is a quick summary... (Demo Mode: Add API Key for real answers)",
    ]
    if 'python' in prompt.lower():
        return "Python is interpreted, high-level, and general-purpose. (Demo Mode)"
    return f"AI Assistant: {random.choice(responses)}"

def get_ai_response(prompt):
    """
    Fetches a response from Google Gemini, or falls back to mock data.
    """
    if not configure_genai():
        return get_mock_response(prompt)
    
    model_names = ['gemini-1.5-flash', 'gemini-flash-latest', 'gemini-pro']
    
    for model_name in model_names:
        try:
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            return response.text
        except Exception:
            continue
            
    return get_mock_response(prompt)

def generate_quiz_questions(topic, count=5, difficulty_distribution=None):
    """
    Generates quiz questions in JSON format with difficulty levels.
    
    Args:
        topic: The subject/topic for questions
        count: Total number of questions
        difficulty_distribution: Dict like {"easy": 3, "medium": 5, "hard": 2}
    
    Returns:
        List of question dicts with structure:
        [{'question': '...', 'options': {'A': '...', 'B': '...', 'C': '...', 'D': '...'}, 
          'answer': 'A', 'difficulty': 'medium'}, ...]
    """
    if not configure_genai():
        # Mock Quiz Data
        return [{
            'question': f'Sample Question {i+1} about {topic} (Demo Mode)?',
            'options': {
                'A': 'Option A',
                'B': 'Option B',
                'C': 'Option C',
                'D': 'Option D'
            },
            'answer': 'A',
            'difficulty': 'medium'
        } for i in range(count)]

    # Build difficulty instruction
    if difficulty_distribution:
        diff_str = ", ".join([f"{v} {k}" for k, v in difficulty_distribution.items()])
        difficulty_instruction = f"Generate {diff_str} questions. "
    else:
        difficulty_instruction = f"Generate {count} questions with mixed difficulty. "

    # Priority list: 1.5-flash-8b (High availability), 1.5-flash, 1.0-pro
    model_names = ['gemini-1.5-flash-8b', 'gemini-1.5-flash', 'gemini-1.5-flash-latest', 'gemini-pro']
    import time
    import random
    
    for model_name in model_names:
        retries = 5 
        backoff = 5 # Longer initial pause for exhausted quotas
        
        for attempt in range(retries):
            try:
                if not configure_genai():
                    raise ValueError("AI configuration failed or API Key missing")
                    
                model = genai.GenerativeModel(model_name)
                prompt = (
                    f"You are a subject matter expert. {difficulty_instruction} All questions MUST be about the topic: '{topic}'. "
                    "Return ONLY a valid JSON array with this exact structure: "
                    "[{\"question\": \"...\", \"options\": {\"A\": \"...\", \"B\": \"...\", \"C\": \"...\", \"D\": \"...\"}, "
                    "\"answer\": \"A|B|C|D\", \"difficulty\": \"easy|medium|hard\"}, ...]. "
                    "The 'answer' field MUST be the key (A, B, C, or D) corresponding to the correct option. "
                    "Do not include any extra text, markdown formatting, or explanations. Only return the JSON array."
                )
                
                response = model.generate_content(
                    prompt,
                    request_options={"timeout": 60}
                )
                
                if not response or not response.text:
                    raise ValueError("No response from AI model")
                
                # Robust JSON extraction
                raw_text = response.text.strip()
                start = raw_text.find('[')
                end = raw_text.rfind(']') + 1
                if start != -1 and end != 0:
                    text = raw_text[start:end]
                else:
                    text = raw_text.replace('```json', '').replace('```', '').strip()
                    
                questions = json.loads(text)
                
                if not isinstance(questions, list) or len(questions) == 0:
                    raise ValueError("AI returned an empty or invalid list")
                
                return questions
                
            except Exception as e:
                error_msg = str(e)
                print(f"AI Generation Attempt {attempt+1} Error ({model_name}): {error_msg}")
                
                # If we have a failure, let's see why (on the very last retry or if critical)
                if attempt == retries - 1:
                    try:
                        if 'response' in locals() and hasattr(response, 'text'):
                           print(f"RAW AI OUTPUT ON FAILURE: {response.text[:500]}...")
                    except: pass

                # Handle Quota / Rate Limit (429) specifically
                if "429" in error_msg or "quota" in error_msg.lower():
                    if attempt < retries - 1:
                        # Add some jitter to avoid synchronized retries
                        jitter = random.uniform(0.5, 1.5)
                        wait_time = (backoff * jitter)
                        print(f"Quota exceeded (429). Retrying in {wait_time:.1f}s...")
                        time.sleep(wait_time)
                        backoff *= 2 # Exponential backoff
                        continue
                
                # For basic failures (500 etc) or model-not-found, just try next model
                break
            
    # Final fallback if all models and retries fail: Smart Mock Data
    print("AI Quota fully exhausted or key restricted. Activating Smart Fallback...")
    return get_smart_mock_questions(topic, count)

def get_smart_mock_questions(topic, count):
    """
    Generates high-quality mock questions when AI is unavailable.
    """
    subjects = {
        "python": [
            "What is the output of 'print(type([]))'?",
            "Which keyword is used to create a function in Python?",
            "What is the correct way to start a 'for' loop?",
            "How do you insert an element at the end of a list?",
            "Which of the following is an immutable data type?"
        ],
        "django": [
            "What is the command to start a new Django project?",
            "Which file is used for URL routing in Django?",
            "What is the purpose of 'models.py'?",
            "How do you perform a database migration?",
            "Which decorator is used to restrict a view to logged-in users?"
        ]
    }
    
    # Try to find matching subject or use generic
    key = next((k for k in subjects.keys() if k in topic.lower()), None)
    questions = subjects.get(key, [f"Conceptual Question about {topic} #{i+1}?" for i in range(count)])
    
    mock_data = []
    for i in range(count):
        q_text = questions[i % len(questions)]
        mock_data.append({
            "question": q_text,
            "options": {"A": "Option 1", "B": "Option 2", "C": "Option 3", "D": "Option 4"},
            "answer": "A",
            "difficulty": "medium"
        })
    return mock_data

def generate_feedback(topic, score, total, student_answers, questions):
    """
    Generates AI feedback for a student's test performance.
    
    Args:
        topic: Test topic
        score: Student's score
        total: Total possible score
        student_answers: Dict of student's answers
        questions: List of question dicts
    
    Returns:
        String with personalized feedback
    """
    if not configure_genai():
        percentage = (score / total * 100) if total > 0 else 0
        return f"You scored {score}/{total} ({percentage:.1f}%) on {topic}. (Demo Mode - Add API Key for detailed feedback)"
    
    # Build context
    percentage = (score / total * 100) if total > 0 else 0
    wrong_questions = []
    
    for i, q in enumerate(questions):
        q_id = str(i + 1)
        student_ans = student_answers.get(q_id, '')
        correct_ans = q.get('answer', '')
        
        if student_ans != correct_ans:
            wrong_questions.append({
                'question': q.get('question', ''),
                'student_answer': student_ans,
                'correct_answer': correct_ans
            })
    
    model_names = ['gemini-1.5-flash', 'gemini-flash-latest', 'gemini-pro']
    
    for model_name in model_names:
        try:
            model = genai.GenerativeModel(model_name)
            prompt = (
                f"You are an expert academic tutor. A student has just completed a comprehensive test on the topic: '{topic}'.\n\n"
                f"Results:\n"
                f"- Score: {score} out of {total}\n"
                f"- Percentage: {percentage:.1f}%\n\n"
                f"Please provide a VERY DETAILED, structured, and insightful feedback report (at least 200-300 words). "
                f"1. Start with a motivating opening based on their score.\n"
                f"2. Provide a deep analysis of their strengths.\n"
                f"3. Identify specific knowledge gaps based on the questions they missed.\n"
                f"4. Give a concrete step-by-step study plan to master this topic.\n\n"
                f"Be supportive, professional, and actionable. Use paragraphs for readability."
            )
            
            if wrong_questions:
                prompt += f"\n\nThey struggled with these areas: {', '.join([w['question'][:50] for w in wrong_questions[:3]])}"
            
            response = model.generate_content(prompt)
            return response.text.strip()
        except Exception:
            continue
    
    return f"You scored {score}/{total} ({percentage:.1f}%) on {topic}. Keep practicing!"

