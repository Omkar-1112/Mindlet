import os
from groq import Groq
import json

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")

try:
    client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None
except Exception:
    client = None

async def generate_intervention() -> dict:
    if not client:
        # Return fallback intervention if Groq is not configured
        return {
            "title": "Focus Reset Challenge",
            "question": "Which SQL clause filters aggregated results?",
            "options": ["A. HAVING", "B. WHERE", "C. ORDER BY", "D. LIMIT"],
            "correct_option": "A. HAVING"
        }
    
    prompt = """
    Generate a quick, engaging cognitive reset task for a software developer.
    It should be a multiple-choice question about programming, logic, or computer science.
    Output only valid JSON in this exact format, with NO OTHER TEXT.
    {
      "title": "Focus Reset Challenge",
      "question": "<the question text>",
      "options": ["A. <option 1>", "B. <option 2>", "C. <option 3>", "D. <option 4>"],
      "correct_option": "<the exact string of the correct option>"
    }
    """
    
    try:
        chat_completion = client.chat.completions.create(
            messages=[{"role": "user", "content": prompt}],
            model="llama3-8b-8192",
            temperature=0.7,
            response_format={"type": "json_object"}
        )
        response_json = json.loads(chat_completion.choices[0].message.content)
        return response_json
    except Exception as e:
        print(f"Error calling Groq API: {e}")
        return {
            "title": "Breathing Reset",
            "question": "Take 3 deep breaths before returning to work.",
            "options": ["A. Done", "B. Ignore"],
            "correct_option": "A. Done"
        }
